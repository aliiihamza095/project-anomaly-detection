"""The two detectors: a statistical (z-score and rules) detector and an Isolation Forest."""
from dataclasses import dataclass
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

from .features import FEATURES

RULE_NAMES = ["unusual_hour", "new_device", "rare_location", "failure_burst", "unusual_move"]
NO_RULE = 99.0     # a threshold that never fires, used to switch a rule off


@dataclass
class StatisticalDetector:
    hour_z: float = 3.0        # hour more than this many spreads from the user's usual hour
    loc_rarity: float = 4.6    # about "used in fewer than 0.5% of the user's training logins"
    burst: int = 5             # this many failures within 10 minutes
    move: float = NO_RULE      # unusual move from the previous login's place (off by default)

    def rule_flags(self, feats):
        return pd.DataFrame({
            "unusual_hour": (feats["hour_z"] > self.hour_z).astype(int),
            "new_device": feats["new_device"].astype(int),
            "rare_location": (feats["loc_rarity"] > self.loc_rarity).astype(int),
            "failure_burst": (feats["fails_10m"] >= self.burst).astype(int),
            "unusual_move": ((feats["move_rarity"] > self.move).astype(int) if "move_rarity" in feats else 0),
        }, index=feats.index)

    def score(self, feats):
        """Number of rules that fire (0 to 5)."""
        return self.rule_flags(feats).sum(axis=1)

    def predict(self, feats):
        return (self.score(feats) >= 1).astype(int)


class IsolationForestDetector:
    def __init__(self, quantile=0.96, seed=42, n_estimators=100, max_samples=256):
        self.quantile = quantile
        self.model = IsolationForest(n_estimators=n_estimators, max_samples=max_samples, random_state=seed)
        self._train_scores = None
        self.threshold = None

    def fit(self, train_feats):
        self.model.fit(train_feats[FEATURES])
        self._train_scores = self.score(train_feats).values
        self.set_quantile(self.quantile)
        return self

    def set_quantile(self, quantile):
        """Flag logins whose score is above this quantile of the training scores."""
        self.quantile = quantile
        self.threshold = float(np.quantile(self._train_scores, quantile))

    def score(self, feats):
        return pd.Series(-self.model.score_samples(feats[FEATURES]), index=feats.index)

    def predict(self, feats):
        return (self.score(feats) > self.threshold).astype(int)
