"""Metrics. The labels (is_anomaly, anomaly_type, benign_event) are used here and nowhere else."""
import numpy as np
from sklearn.metrics import (average_precision_score, confusion_matrix, f1_score,
                             precision_score, recall_score)


def evaluate(df, pred, score=None):
    y = df["is_anomaly"].values
    pred = np.asarray(pred)
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    res = {
        "precision": round(float(precision_score(y, pred, zero_division=0)), 3),
        "recall": round(float(recall_score(y, pred, zero_division=0)), 3),
        "f1": round(float(f1_score(y, pred, zero_division=0)), 3),
        "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp),
        "fp_pct_of_normal": round(100 * fp / max(tn + fp, 1), 2),
    }
    if score is not None:
        res["pr_auc"] = round(float(average_precision_score(y, score)), 3)
    t = df.assign(pred=pred)
    res["recall_by_type"] = t[t.is_anomaly == 1].groupby("anomaly_type")["pred"].mean().round(2).to_dict()
    ben = t[t.benign_event != "none"]
    res["benign_flagged"] = ben.groupby("benign_event")["pred"].mean().round(2).to_dict()
    res["benign_n"] = ben.groupby("benign_event").size().to_dict()
    return res


def best_by_f1(candidates):
    """candidates: list of (parameters, f1). Returns the parameters with the highest F1."""
    return max(candidates, key=lambda c: c[1])[0]
