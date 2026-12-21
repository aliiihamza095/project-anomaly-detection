import os
import sys
import pandas as pd
import pytest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.analyze import analyze, missing_columns

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "login_data.csv")
MINIMAL = ["user_id", "timestamp", "device_id", "location_category", "login_result", "failed_attempts"]


def test_analyze_demo_file_with_labels():
    out = analyze(pd.read_csv(DATA))
    s = out["summary"]
    assert s["rows"] > 10000 and s["flagged"] > 0 and s["baseline_days"] < s["days"]
    assert out["has_labels"] and out["metrics"]["recall"] > 0.5
    assert {"risk_level", "reasons", "period"} <= set(out["results"].columns)


def test_analyze_minimal_columns_without_labels():
    out = analyze(pd.read_csv(DATA)[MINIMAL])
    assert out["metrics"] is None and out["summary"]["flagged"] > 0
    assert any("round_trip_time_ms" in n for n in out["notes"])


def test_missing_required_column_is_reported():
    df = pd.read_csv(DATA).drop(columns=["device_id"])
    assert missing_columns(df) == ["device_id"]
    with pytest.raises(ValueError):
        analyze(df)


def test_file_that_is_too_short_is_rejected():
    df = pd.read_csv(DATA)
    with pytest.raises(ValueError):
        analyze(df[df["timestamp"] < "2026-09-03"])


def test_unreadable_timestamps_are_dropped_with_a_note():
    df = pd.read_csv(DATA)
    df.loc[:4, "timestamp"] = "not a date"
    out = analyze(df)
    assert any("unreadable timestamp" in n for n in out["notes"])
