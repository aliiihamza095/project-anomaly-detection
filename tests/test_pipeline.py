import os
import sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.generator import generate
from src.preprocess import load_data, time_split
from src.profiles import build_profiles, circular_hour_stats
from src.features import extract_features, ALL_FEATURES
from src.detectors import StatisticalDetector
from src.risk import risk_level, risk_points
from src.evaluation import evaluate
from src.pipeline import run

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "login_data.csv")


def test_generator_is_reproducible():
    a, _ = generate(42)
    b, _ = generate(42)
    c, _ = generate(7)
    assert a.equals(b)
    assert not a.equals(c)


def test_dataset_meets_brief_requirements():
    df, users = generate(42)
    assert len(df) >= 10000 and df.user_id.nunique() >= 50
    for col in ["user_id", "timestamp", "device_id", "os", "location_category", "login_result", "failed_attempts", "is_anomaly"]:
        assert col in df.columns
    assert df.isna().sum().sum() == 0


def test_circular_hour_handles_midnight():
    mean_h, std_h = circular_hour_stats([23.0, 23.5, 0.5, 1.0])
    assert mean_h > 23 or mean_h < 1.5      # centred near midnight, not at noon
    assert std_h >= 1.0


def test_profiles_and_features():
    df = load_data(DATA)
    train, _, _ = time_split(df)
    profiles = build_profiles(train)
    assert set(profiles.users) == set(train.user_id.unique())
    feats = extract_features(df, profiles)
    assert list(feats.columns) == ALL_FEATURES and feats.isna().sum().sum() == 0


def test_statistical_detector_flags_burst_and_new_device():
    feats = pd.DataFrame({"hour_z": [0.5, 0.5, 0.5], "new_device": [0, 1, 0], "loc_rarity": [1.0, 1.0, 1.0],
                          "fails_10m": [0, 0, 6], "failed_attempts": [0, 0, 6], "rtt_z": [0, 0, 0], "hour_dev": [0, 0, 0], "logins_60m": [1, 1, 1]})
    pred = StatisticalDetector().predict(feats)
    assert list(pred) == [0, 1, 1]


def test_risk_levels():
    pts = pd.Series([0, 1, 2, 3, 5])
    assert list(risk_level(pts)) == ["None", "Low", "Medium", "High", "High"]
    rules = pd.DataFrame({"a": [1, 0], "b": [1, 1]})
    assert list(risk_points(rules, pd.Series([1, 0]))) == [3, 1]


def test_evaluation_metrics_on_small_example():
    df = pd.DataFrame({"is_anomaly": [1, 1, 0, 0], "anomaly_type": ["x", "y", "none", "none"], "benign_event": ["none"] * 4})
    res = evaluate(df, [1, 0, 1, 0])
    assert (res["tp"], res["fp"], res["fn"], res["tn"]) == (1, 1, 1, 1)
    assert res["precision"] == 0.5 and res["recall"] == 0.5


def test_end_to_end_pipeline(tmp_path):
    out = run(data_path=DATA, out_dir=str(tmp_path), save_figures=False)
    r = out["results"]
    assert r["combined"]["recall"] > 0.5 and r["statistical"]["f1"] > r["iforest"]["f1"] - 0.5
    assert (tmp_path / "metrics.json").exists() and (tmp_path / "alerts.csv").exists()
    assert set(out["alerts"].risk_level) <= {"Low", "Medium", "High"}


def test_extended_isolation_forest_scores_outliers_higher():
    import numpy as np, pandas as pd
    from src.eif import ExtendedIsolationForestDetector
    rng = np.random.default_rng(0)
    train = pd.DataFrame(rng.normal(size=(600, 3)), columns=["a", "b", "c"])
    test = pd.DataFrame([[0.0, 0.0, 0.0], [8.0, 8.0, 8.0]], columns=["a", "b", "c"])
    s = ExtendedIsolationForestDetector(seed=1).fit(train).score(test)
    assert s.iloc[1] > s.iloc[0]


def test_move_rule_is_off_by_default_and_fires_when_switched_on():
    import pandas as pd
    from src.detectors import StatisticalDetector
    feats = pd.DataFrame({"hour_z": [0.0], "new_device": [0], "loc_rarity": [0.0], "fails_10m": [0], "move_rarity": [5.0]})
    assert StatisticalDetector().predict(feats).iloc[0] == 0
    assert StatisticalDetector(move=4.5).predict(feats).iloc[0] == 1
