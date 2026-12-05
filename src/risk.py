"""Risk level and plain-language reasons for every flagged login."""
import pandas as pd
from .detectors import RULE_NAMES

LEVELS = {0: "None", 1: "Low", 2: "Medium", 3: "High"}


def risk_points(rule_flags, if_flag):
    """One point per statistical rule that fires, plus one if the Isolation Forest flags the login."""
    return rule_flags.sum(axis=1) + if_flag


def risk_level(points):
    """1 point is Low, 2 is Medium, 3 or more is High."""
    return points.clip(upper=3).map(LEVELS)


def explain(feats_row, rule_row, if_flag, df_row):
    reasons = []
    if rule_row["unusual_hour"]:
        reasons.append(f"unusual hour ({feats_row['hour_dev']:.1f} h from the user's usual time)")
    if rule_row["new_device"]:
        reasons.append("new device")
    if rule_row["rare_location"]:
        reasons.append(f"rare location ({df_row['location_category']})")
    if rule_row["failure_burst"]:
        reasons.append(f"burst of {int(feats_row['fails_10m'])} failed logins in 10 minutes")
    if if_flag and not reasons:
        reasons.append("unusual combination of features (Isolation Forest)")
    elif if_flag:
        reasons.append("also unusual overall (Isolation Forest)")
    return "; ".join(reasons)


def build_alerts(df, feats, rule_flags, if_flag):
    """Table of flagged logins with risk points, risk level and reasons."""
    points = risk_points(rule_flags, if_flag)
    flagged = points >= 1
    rows = []
    for idx in df.index[flagged]:
        rows.append({
            "login_id": df.at[idx, "login_id"], "timestamp": df.at[idx, "timestamp"], "user_id": df.at[idx, "user_id"],
            "location_category": df.at[idx, "location_category"], "device_id": df.at[idx, "device_id"],
            "risk_points": int(points[idx]), "risk_level": LEVELS[min(int(points[idx]), 3)],
            "reasons": explain(feats.loc[idx], rule_flags.loc[idx], int(if_flag[idx]), df.loc[idx]),
            "is_anomaly": int(df.at[idx, "is_anomaly"]), "anomaly_type": df.at[idx, "anomaly_type"],
            "benign_event": df.at[idx, "benign_event"],
        })
    return pd.DataFrame(rows)
