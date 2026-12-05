"""End-to-end run: load, split, build profiles and features, tune, detect, score and save results."""
import json
import os
import itertools
import numpy as np
import pandas as pd
from .generator import main as generate_data
from .preprocess import load_data, time_split
from .profiles import build_profiles
from .features import extract_features
from .detectors import StatisticalDetector, IsolationForestDetector
from .evaluation import evaluate
from .risk import build_alerts, risk_points, risk_level
from . import plots

SEED = 42
STAT_GRID = {"hour_z": [2.5, 3.0, 3.5, 4.0], "loc_rarity": [3.5, 4.6, 5.0], "burst": [3, 4, 5, 6]}
IF_QUANTILES = [0.90, 0.92, 0.94, 0.95, 0.96, 0.97, 0.98, 0.99]


def f1_of(df, pred):
    return evaluate(df, pred)["f1"]


def run(data_path="data/login_data.csv", out_dir="results", seed=SEED, save_figures=True):
    if not os.path.exists(data_path):
        generate_data(os.path.dirname(data_path) or ".", seed)
    df = load_data(data_path)
    train, valid, test = time_split(df)
    profiles = build_profiles(train)
    feats = extract_features(df, profiles)

    # ---- tune on the validation days only
    best_stat, best_f1 = None, -1
    for hz, lr, bu in itertools.product(*STAT_GRID.values()):
        det = StatisticalDetector(hz, lr, bu)
        f1 = f1_of(df.loc[valid.index], det.predict(feats.loc[valid.index]))
        if f1 > best_f1: best_stat, best_f1 = det, f1
    forest = IsolationForestDetector(seed=seed).fit(feats.loc[train.index])
    best_q, best_if_f1 = None, -1
    for q in IF_QUANTILES:
        forest.set_quantile(q)
        f1 = f1_of(df.loc[valid.index], forest.predict(feats.loc[valid.index]))
        if f1 > best_if_f1: best_q, best_if_f1 = q, f1
    forest.set_quantile(best_q)

    # ---- detect on every login (the profiles and the model only know the training days)
    rules = best_stat.rule_flags(feats)
    if_flag = forest.predict(feats)
    if_score = forest.score(feats)
    points = risk_points(rules, if_flag)
    comb_pred = (points >= 1).astype(int)
    comb_score = points + (if_score.rank(pct=True) * 0.99)    # rule count first, forest score breaks ties

    # ---- final scores on the test days
    ti = test.index; dt = df.loc[ti]
    results = {
        "split": {"train_days": 31, "valid_days": 7, "test_days": int(df.day.max() - 37),
                  "train_rows": len(train), "valid_rows": len(valid), "test_rows": len(test),
                  "test_anomalies": int(dt.is_anomaly.sum())},
        "tuned": {"statistical": {"hour_z": best_stat.hour_z, "loc_rarity": best_stat.loc_rarity, "burst": best_stat.burst,
                                  "validation_f1": best_f1},
                  "iforest": {"quantile": best_q, "validation_f1": best_if_f1}},
        "statistical": evaluate(dt, best_stat.predict(feats.loc[ti]), score=best_stat.score(feats.loc[ti])),
        "iforest": evaluate(dt, if_flag.loc[ti], score=if_score.loc[ti]),
        "combined": evaluate(dt, comb_pred.loc[ti], score=comb_score.loc[ti]),
    }

    # ---- alerts with risk level and reasons (all days; the split column says which period)
    alerts = build_alerts(df, feats, rules, if_flag)
    split_of = pd.Series(np.where(df.day < 31, "train", np.where(df.day < 38, "validation", "test")), index=df.index)
    alerts["split"] = alerts["login_id"].map(dict(zip(df.login_id, split_of)))
    test_alerts = alerts[alerts.split == "test"]
    rows = []
    for lvl in ["Low", "Medium", "High"]:
        a = test_alerts[test_alerts.risk_level == lvl]
        rows.append({"risk_level": lvl, "alerts": len(a), "injected_anomalies": int((a.is_anomaly == 1).sum()),
                     "harmless_events": int(((a.is_anomaly == 0) & (a.benign_event != "none")).sum()),
                     "precision": round(float((a.is_anomaly == 1).mean()), 3) if len(a) else None})
    results["risk_levels"] = rows

    results["example_user"] = test_alerts.user_id.value_counts().index[0]
    os.makedirs(out_dir, exist_ok=True)
    json.dump(results, open(os.path.join(out_dir, "metrics.json"), "w"), indent=1)
    alerts.to_csv(os.path.join(out_dir, "alerts.csv"), index=False)
    if save_figures:
        fd = os.path.join(out_dir, "figures"); os.makedirs(fd, exist_ok=True)
        y = dt.is_anomaly.values
        plots.plot_pr_curves(y, {"stat": ("Statistical", best_stat.score(feats.loc[ti]).values),
                                 "if": ("Isolation Forest", if_score.loc[ti].values),
                                 "comb": ("Combined", comb_score.loc[ti].values)}).savefig(os.path.join(fd, "pr_curves.png"), dpi=220)
        plots.plot_recall_by_type(results).savefig(os.path.join(fd, "recall_by_type.png"), dpi=220)
        plots.plot_alerts_by_risk(test_alerts).savefig(os.path.join(fd, "alerts_by_risk.png"), dpi=220)
        plots.plot_confusion(results["combined"]).savefig(os.path.join(fd, "confusion_combined.png"), dpi=220)
        u = results["example_user"]
        plots.plot_user_timeline(df[df.user_id == u], alerts[alerts.user_id == u]).savefig(os.path.join(fd, "user_timeline.png"), dpi=220)
    return {"results": results, "df": df, "alerts": alerts, "feats": feats}
