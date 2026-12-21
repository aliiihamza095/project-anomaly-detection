"""Analyze any login CSV: learn normal behavior from the earlier days of the file, then flag unusual logins afterwards."""
import json
import os
import numpy as np
import pandas as pd
from .profiles import build_profiles
from .features import extract_features
from .detectors import StatisticalDetector, IsolationForestDetector
from .risk import build_alerts, risk_points, risk_level
from .evaluation import evaluate

REQUIRED = ["user_id", "timestamp", "device_id", "location_category", "login_result", "failed_attempts"]
OPTIONAL = ["login_id", "round_trip_time_ms", "is_anomaly", "anomaly_type", "benign_event"]


def missing_columns(df):
    return [c for c in REQUIRED if c not in df.columns]


def default_stat_detector(results_path="results/metrics.json"):
    """Use the thresholds tuned in the main run when they are available."""
    if os.path.exists(results_path):
        t = json.load(open(results_path))["tuned"]["statistical"]
        return StatisticalDetector(t["hour_z"], t["loc_rarity"], int(t["burst"]))
    return StatisticalDetector()


def prepare(df):
    """Clean an uploaded table. Returns (clean_df, has_labels, notes)."""
    notes = []
    gone = missing_columns(df)
    if gone:
        raise ValueError("Missing required columns: " + ", ".join(gone))
    df = df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    bad = int(df["timestamp"].isna().sum())
    if bad:
        notes.append(f"{bad} rows with an unreadable timestamp were dropped.")
        df = df.dropna(subset=["timestamp"])
    df["failed_attempts"] = pd.to_numeric(df["failed_attempts"], errors="coerce").fillna(0)
    df["login_result"] = df["login_result"].astype(str).str.lower().str.strip()
    for c in ["user_id", "device_id", "location_category"]:
        df[c] = df[c].astype(str)
    if "round_trip_time_ms" not in df.columns:
        df["round_trip_time_ms"] = 0.0
        notes.append("No round_trip_time_ms column, so network timing is ignored.")
    df["round_trip_time_ms"] = pd.to_numeric(df["round_trip_time_ms"], errors="coerce").fillna(0)
    has_labels = "is_anomaly" in df.columns
    df["is_anomaly"] = pd.to_numeric(df["is_anomaly"], errors="coerce").fillna(0).astype(int) if has_labels else 0
    for c in ["anomaly_type", "benign_event"]:
        if c not in df.columns:
            df[c] = "none"
    df = df.sort_values("timestamp").reset_index(drop=True)
    if "login_id" not in df.columns or df["login_id"].duplicated().any():
        if "login_id" in df.columns:
            notes.append("login_id values were not unique, so new row numbers were used.")
        df["login_id"] = [f"R{i + 1:07d}" for i in range(len(df))]
    df["day"] = (df["timestamp"] - df["timestamp"].min().normalize()).dt.days
    df["hour"] = df["timestamp"].dt.hour + df["timestamp"].dt.minute / 60
    return df, has_labels, notes


def default_quantile(results_path="results/metrics.json", fallback=0.96):
    """Isolation Forest quantile tuned in the main run, if available."""
    if os.path.exists(results_path):
        return float(json.load(open(results_path))["tuned"]["iforest"]["quantile"])
    return fallback


def analyze(df_raw, baseline_share=0.7, stat=None, quantile=None, seed=42):
    """Learn from the first part of the file and check the rest.
    Returns a dict with the cleaned data, per-login results, alerts, a summary, notes and optional metrics."""
    df, has_labels, notes = prepare(df_raw)
    n_days = int(df["day"].max()) + 1
    if n_days < 5:
        raise ValueError("The file must cover at least 5 days, so that there is a baseline and a period to check.")
    base_days = min(max(1, int(round(n_days * baseline_share))), n_days - 1)
    train = df[df["day"] < base_days]
    if len(train) < 200:
        raise ValueError(f"The baseline period has only {len(train)} logins. At least 200 are needed to learn normal behavior.")
    profiles = build_profiles(train)
    known = df["user_id"].isin(profiles.users)
    skipped = int((~known).sum())
    if skipped:
        notes.append(f"{skipped} logins from users with no baseline history were skipped.")
    d = df[known]
    feats = extract_features(d, profiles)
    stat = stat or default_stat_detector()
    quantile = default_quantile() if quantile is None else quantile
    rules = stat.rule_flags(feats)
    forest = IsolationForestDetector(quantile=quantile, seed=seed).fit(feats.loc[train.index.intersection(feats.index)])
    if_flag = forest.predict(feats)
    points = risk_points(rules, if_flag)
    alerts = build_alerts(d, feats, rules, if_flag)
    alerts["period"] = np.where(alerts["login_id"].isin(train["login_id"]), "baseline", "checked")

    cols = ["login_id", "timestamp", "user_id", "device_id", "location_category", "login_result", "failed_attempts", "round_trip_time_ms"]
    results = d[cols].copy()
    results["period"] = np.where(d["day"] < base_days, "baseline", "checked")
    results["risk_points"] = points
    results["risk_level"] = risk_level(points).replace({"None": ""})
    results = results.merge(alerts[["login_id", "reasons"]], on="login_id", how="left").fillna({"reasons": ""})
    checked = d["day"] >= base_days
    chk_alerts = alerts[alerts.period == "checked"]
    summary = {
        "rows": len(df), "users": int(df.user_id.nunique()), "days": n_days, "baseline_days": base_days,
        "baseline_rows": len(train), "checked_rows": int(checked.sum()), "flagged": len(chk_alerts),
        "by_level": chk_alerts["risk_level"].value_counts().reindex(["Low", "Medium", "High"], fill_value=0).to_dict(),
        "start": str(df.timestamp.min()), "end": str(df.timestamp.max()),
    }
    metrics = None
    if has_labels and d.loc[checked, "is_anomaly"].sum() > 0:
        dc = d[checked]
        metrics = evaluate(dc, (points.loc[dc.index] >= 1).astype(int))
    return {"df": df, "results": results, "alerts": alerts, "summary": summary, "notes": notes, "metrics": metrics, "has_labels": has_labels}
