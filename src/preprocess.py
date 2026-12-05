"""Loading the login data and splitting it by time."""
import pandas as pd


def load_data(path="data/login_data.csv"):
    """Read the CSV, sort by time and add helper columns (day number and hour of day)."""
    df = pd.read_csv(path, parse_dates=["timestamp"])
    df = df.sort_values("timestamp").reset_index(drop=True)
    df["day"] = (df["timestamp"] - df["timestamp"].min().normalize()).dt.days
    df["hour"] = df["timestamp"].dt.hour + df["timestamp"].dt.minute / 60
    return df


def time_split(df, train_days=31, valid_days=7):
    """Training days come first, then validation days (for tuning), then test days (for the final score)."""
    train = df[df["day"] < train_days]
    valid = df[(df["day"] >= train_days) & (df["day"] < train_days + valid_days)]
    test = df[df["day"] >= train_days + valid_days]
    return train, valid, test
