"""Charts used both by the pipeline (saved as PNG files) and by the Streamlit dashboard."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import precision_recall_curve

plt.rcParams.update({"font.family": "DejaVu Serif", "font.size": 8, "axes.titlesize": 9,
                     "axes.spines.top": False, "axes.spines.right": False})
COLORS = {"stat": "#4C72B0", "if": "#DD8452", "comb": "#55A868"}


def plot_pr_curves(y, scores):
    """scores: dict name -> (label, score array)."""
    fig, ax = plt.subplots(figsize=(4.2, 3.0))
    for key, (label, s) in scores.items():
        p, r, _ = precision_recall_curve(y, s)
        ax.plot(r, p, label=label, color=COLORS[key], lw=1.4)
    ax.set_xlabel("Recall"); ax.set_ylabel("Precision"); ax.set_ylim(0, 1.02); ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    return fig


def plot_recall_by_type(results):
    types = list(results["combined"]["recall_by_type"].keys())
    fig, ax = plt.subplots(figsize=(6.2, 2.5)); w = 0.27; x = np.arange(len(types))
    for k, (key, label) in enumerate([("statistical", "Statistical"), ("iforest", "Isolation Forest"), ("combined", "Combined")]):
        ax.bar(x + (k - 1) * w, [results[key]["recall_by_type"].get(t, 0) for t in types], w, label=label,
               color=list(COLORS.values())[k])
    ax.set_xticks(x); ax.set_xticklabels([t.replace("_", "\n") for t in types]); ax.set_ylabel("Recall"); ax.set_ylim(0, 1.05)
    ax.legend(frameon=False, fontsize=7, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.22))
    fig.tight_layout()
    return fig


def plot_alerts_by_risk(alerts):
    """Stacked bars: for each risk level, how many alerts were injected anomalies, harmless events or other normal logins."""
    levels = ["Low", "Medium", "High"]
    anomaly = [int(((alerts.risk_level == l) & (alerts.is_anomaly == 1)).sum()) for l in levels]
    benign = [int(((alerts.risk_level == l) & (alerts.is_anomaly == 0) & (alerts.benign_event != "none")).sum()) for l in levels]
    other = [int(((alerts.risk_level == l) & (alerts.is_anomaly == 0) & (alerts.benign_event == "none")).sum()) for l in levels]
    fig, ax = plt.subplots(figsize=(4.2, 2.8))
    ax.bar(levels, anomaly, color="#C44E52", label="injected anomaly")
    ax.bar(levels, benign, bottom=anomaly, color="#CCB974", label="harmless unusual event")
    ax.bar(levels, other, bottom=np.add(anomaly, benign), color="#8c8c8c", label="other normal login")
    ax.set_ylabel("Alerts"); ax.legend(frameon=False, fontsize=7, loc="upper left")
    fig.tight_layout()
    return fig


def plot_confusion(res, title="Combined detector"):
    cm = np.array([[res["tn"], res["fp"]], [res["fn"], res["tp"]]])
    fig, ax = plt.subplots(figsize=(3.2, 2.8))
    ax.imshow(cm, cmap="Blues")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{cm[i, j]:,}", ha="center", va="center", color="white" if cm[i, j] > cm.max() / 2 else "black")
    ax.set_xticks([0, 1]); ax.set_xticklabels(["normal", "anomaly"]); ax.set_yticks([0, 1]); ax.set_yticklabels(["normal", "anomaly"])
    ax.set_xlabel("Predicted"); ax.set_ylabel("Actual"); ax.set_title(title)
    fig.tight_layout()
    return fig


def plot_user_timeline(df_user, alerts_user):
    """Hour of day of one user's logins over the days, with flagged logins marked."""
    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    ax.scatter(df_user["day"], df_user["hour"], s=6, color="#9ecae1", label="login")
    if len(alerts_user):
        a = alerts_user.merge(df_user[["login_id", "day", "hour"]], on="login_id")
        colors = a["risk_level"].map({"Low": "#CCB974", "Medium": "#DD8452", "High": "#C44E52"})
        ax.scatter(a["day"], a["hour"], s=28, c=colors, edgecolor="black", linewidth=0.4, label="flagged")
    ax.set_xlabel("Day"); ax.set_ylabel("Hour of day"); ax.set_ylim(-0.5, 24.5); ax.legend(frameon=False, fontsize=7, loc="upper right")
    fig.tight_layout()
    return fig
