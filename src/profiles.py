"""Normal profile of every user, built from the training days only."""
from dataclasses import dataclass, field
import numpy as np


@dataclass
class Profiles:
    users: dict = field(default_factory=dict)   # user_id -> dict with hour, device and location habits
    rtt: dict = field(default_factory=dict)     # location_category -> (mean, std) of round-trip time


def circular_hour_stats(hours):
    """Mean hour and spread on a 24-hour circle, so 23:00 and 01:00 count as close."""
    ang = np.asarray(hours) / 24 * 2 * np.pi
    s, c = np.sin(ang).mean(), np.cos(ang).mean()
    r = max(float(np.hypot(s, c)), 1e-6)
    mean_h = (np.arctan2(s, c) % (2 * np.pi)) * 24 / (2 * np.pi)
    std_h = np.sqrt(-2 * np.log(min(r, 0.999999))) * 24 / (2 * np.pi)
    return float(mean_h), float(max(std_h, 1.0))   # spread never below one hour


def build_profiles(train):
    profiles = Profiles()
    for uid, g in train.groupby("user_id"):
        mean_h, std_h = circular_hour_stats(g["hour"].values)
        profiles.users[uid] = {
            "mean_h": mean_h,
            "std_h": std_h,
            "devices": set(g["device_id"]),
            "loc_freq": g["location_category"].value_counts(normalize=True).to_dict(),
            "daily_logins": float(g.groupby("day").size().mean()),
        }
    stats = train.groupby("location_category")["round_trip_time_ms"].agg(["mean", "std"])
    profiles.rtt = {loc: (float(r["mean"]), float(r["std"]) if r["std"] > 0 else 1.0) for loc, r in stats.iterrows()}
    return profiles
