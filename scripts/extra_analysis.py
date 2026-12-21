"""Extra analyses for the final report: robustness over several data seeds and false alarms by user type.
Run from the project root:  python scripts/extra_analysis.py"""
import json
import os
import sys
import tempfile
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.generator import generate
from src.pipeline import run

SEEDS = list(range(1, 11))


def multi_seed():
    rows = []
    for seed in SEEDS:
        with tempfile.TemporaryDirectory() as tmp:
            df, users = generate(seed)
            path = os.path.join(tmp, "login_data.csv")
            df.to_csv(path, index=False)
            r = run(data_path=path, out_dir=tmp, seed=seed, save_figures=False)["results"]
        for name in ("statistical_base", "statistical", "iforest", "eif", "combined", "combined_eif"):
            m = r[name]
            rows.append({"seed": seed, "detector": name, "precision": m["precision"], "recall": m["recall"], "f1": m["f1"], "fp_pct": m["fp_pct_of_normal"]})
    res = pd.DataFrame(rows)
    summary = res.groupby("detector")[["precision", "recall", "f1", "fp_pct"]].agg(["mean", "std", "min", "max"]).round(3)
    return res, summary


def fairness(out_dir="results"):
    """False alarms by user type on the test days (combined detector)."""
    out = run(save_figures=False)
    df, alerts = out["df"], out["alerts"]
    users = pd.read_csv("data/user_ground_truth.csv")[["user_id", "user_type"]]
    test = df[df["day"] >= 38].merge(users, on="user_id")
    flagged = set(alerts[alerts.split == "test"].login_id)
    test["flagged"] = test["login_id"].isin(flagged)
    normal = test[(test.is_anomaly == 0) & (test.benign_event == "none")]
    table = normal.groupby("user_type").agg(users=("user_id", "nunique"), normal_logins=("login_id", "count"), false_alarms=("flagged", "sum"))
    table["false_alarm_pct"] = (100 * table["false_alarms"] / table["normal_logins"]).round(2)
    anom = test[test.is_anomaly == 1].groupby("user_type").agg(anomalies=("login_id", "count"), found=("flagged", "sum"))
    anom["recall"] = (anom["found"] / anom["anomalies"]).round(2)
    return table.join(anom)


def move_tradeoff():
    """Location 'move' rule: what happens to recall and precision as its threshold is lowered (rules of the base detector)."""
    from src.detectors import StatisticalDetector, NO_RULE
    from src.evaluation import evaluate
    out = run(save_figures=False)
    df, f, base = out["df"], out["feats"], out["stat_base"]
    rows = []
    for mv in [NO_RULE, 5.0, 4.5, 4.0, 3.5, 3.0]:
        d = StatisticalDetector(base.hour_z, base.loc_rarity, base.burst, mv)
        for name, idx in (("validation", out["valid"].index), ("test", out["test"].index)):
            m = evaluate(df.loc[idx], d.predict(f.loc[idx]))
            rows.append({"move_threshold": "off" if mv == NO_RULE else mv, "period": name, "precision": m["precision"],
                         "recall": m["recall"], "f1": m["f1"], "false_positives": m["fp"],
                         "location_change_recall": m["recall_by_type"].get("location_change")})
    return pd.DataFrame(rows)


def importance(n_repeat=5):
    """(a) Drop-one-rule test for the statistical detector; (b) permutation importance for both forests (PR AUC lost)."""
    from sklearn.metrics import average_precision_score
    from src.detectors import StatisticalDetector, RULE_NAMES
    from src.evaluation import evaluate
    from src.features import FEATURES
    out = run(save_figures=False)
    df, f, test, det = out["df"], out["feats"], out["test"], out["stat_base"]
    dt, ft = df.loc[test.index], f.loc[test.index]
    flags = det.rule_flags(ft)
    full = evaluate(dt, (flags.sum(axis=1) >= 1).astype(int))
    rows = []
    for r in RULE_NAMES[:4]:
        keep = flags.drop(columns=[r, "unusual_move"])
        m = evaluate(dt, (keep.sum(axis=1) >= 1).astype(int))
        rows.append({"model": "statistical rules", "item": r, "f1_without_it": m["f1"], "recall_without_it": m["recall"],
                     "f1_drop": round(full["f1"] - m["f1"], 3)})
    y = dt["is_anomaly"].values
    rng = np.random.default_rng(0)
    for name, model in (("Isolation Forest", out["forest"]), ("Extended Isolation Forest", out["eif"])):
        base = average_precision_score(y, model.score(ft))
        for c in FEATURES:
            drops = []
            for _ in range(n_repeat):
                p = ft.copy(); p[c] = rng.permutation(p[c].values)
                drops.append(base - average_precision_score(y, model.score(p)))
            rows.append({"model": name, "item": c, "f1_without_it": None, "recall_without_it": None, "f1_drop": round(float(np.mean(drops)), 3)})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    res, summary = multi_seed()
    os.makedirs("results", exist_ok=True)
    res.to_csv("results/multiseed_runs.csv", index=False)
    summary.to_csv("results/multiseed_summary.csv")
    move_tradeoff().to_csv("results/location_move_tradeoff.csv", index=False)
    importance().to_csv("results/feature_importance.csv", index=False)
    fair = fairness()
    fair.to_csv("results/false_alarms_by_user_type.csv")
    print(summary); print(fair)
