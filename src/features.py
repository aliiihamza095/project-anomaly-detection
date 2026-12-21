"""Eight features computed for every login, relative to the user's own profile."""
import numpy as np
import pandas as pd

FEATURES = ["hour_dev", "hour_z", "new_device", "loc_rarity", "failed_attempts", "rtt_z", "fails_10m", "logins_60m"]
MOVE = "move_rarity"          # ninth feature, used by the location rule only (not by the forests)
ALL_FEATURES = FEATURES + [MOVE]
N_LOCATIONS = 7


def _rolling_count(df, column, window):
    """Per-user count of `column` over the previous time window (including the current login)."""
    out = pd.Series(index=df.index, dtype=float)
    for _, g in df.groupby("user_id"):
        s = g.set_index("timestamp")[column].rolling(window).sum()
        out.loc[g.index] = s.values
    return out


def extract_features(df, profiles):
    f = pd.DataFrame(index=df.index)
    users = profiles.users
    mean_h = df["user_id"].map(lambda u: users[u]["mean_h"])
    std_h = df["user_id"].map(lambda u: users[u]["std_h"])
    f["hour_dev"] = np.abs(((df["hour"] - mean_h + 12) % 24) - 12)
    f["hour_z"] = f["hour_dev"] / std_h
    f["new_device"] = [int(d not in users[u]["devices"]) for u, d in zip(df["user_id"], df["device_id"])]
    f["loc_rarity"] = [-np.log(users[u]["loc_freq"].get(loc, 0.0) + 0.005)
                       for u, loc in zip(df["user_id"], df["location_category"])]
    f["failed_attempts"] = df["failed_attempts"]
    f["rtt_z"] = [(r - profiles.rtt[loc][0]) / profiles.rtt[loc][1]
                  for r, loc in zip(df["round_trip_time_ms"], df["location_category"])]
    tmp = df[["user_id", "timestamp"]].copy()
    tmp["fail"] = (df["login_result"] == "failure").astype(int)
    tmp["one"] = 1
    f["fails_10m"] = _rolling_count(tmp, "fail", "10min")
    f["logins_60m"] = _rolling_count(tmp, "one", "60min")
    f[MOVE] = _move_rarity(df, users)
    return f[ALL_FEATURES]


def _move_rarity(df, users):
    """How unusual is it for this user to go from the previous login's place to this login's place?
    -log of the smoothed share of the user's training moves that went from the previous place to this one."""
    d = df.sort_values(["user_id", "timestamp"])
    prev = d.groupby("user_id")["location_category"].shift().fillna("start")
    out = pd.Series(0.0, index=d.index)
    vals = []
    for u, pv, cur in zip(d["user_id"], prev, d["location_category"]):
        m = users[u]["moves"]
        c = m["counts"].get((pv, cur), 0)
        n = m["totals"].get(pv, 0)
        vals.append(-np.log((c + 0.5) / (n + 0.5 * N_LOCATIONS)))
    out[:] = vals
    return out.reindex(df.index)
