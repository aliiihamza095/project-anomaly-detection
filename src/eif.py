"""Extended Isolation Forest (Hariri et al., 2021): random hyperplane splits instead of axis-parallel ones.
A small numpy implementation, written for this project because scikit-learn does not include it."""
import numpy as np
import pandas as pd

EULER = 0.5772156649


def _c(n):
    """Average path length of an unsuccessful search in a binary tree with n points."""
    if n <= 1: return 0.0
    if n == 2: return 1.0
    return 2.0 * (np.log(n - 1) + EULER) - 2.0 * (n - 1) / n


class _Tree:
    def __init__(self, X, rng, max_depth, extension):
        self.nodes = []          # each node: (normal, point, left, right) or ("leaf", size)
        self._build(X, rng, 0, max_depth, extension)

    def _build(self, X, rng, depth, max_depth, ext):
        idx = len(self.nodes); self.nodes.append(None)
        if depth >= max_depth or len(X) <= 1:
            self.nodes[idx] = ("leaf", len(X)); return idx
        d = X.shape[1]
        n = rng.normal(size=d)
        zero = rng.choice(d, size=d - 1 - ext, replace=False) if ext < d - 1 else []
        n[zero] = 0.0
        p = rng.uniform(X.min(axis=0), X.max(axis=0))
        mask = (X - p) @ n <= 0
        if mask.all() or (~mask).all():
            self.nodes[idx] = ("leaf", len(X)); return idx
        left = self._build(X[mask], rng, depth + 1, max_depth, ext)
        right = self._build(X[~mask], rng, depth + 1, max_depth, ext)
        self.nodes[idx] = (n, p, left, right)
        return idx

    def path_lengths(self, X):
        out = np.zeros(len(X))
        stack = [(0, np.arange(len(X)), 0)]
        while stack:
            i, rows, depth = stack.pop()
            node = self.nodes[i]
            if node[0] is str or isinstance(node[0], str):
                out[rows] = depth + _c(node[1]); continue
            n, p, l, r = node
            mask = (X[rows] - p) @ n <= 0
            if mask.any(): stack.append((l, rows[mask], depth + 1))
            if (~mask).any(): stack.append((r, rows[~mask], depth + 1))
        return out


class ExtendedIsolationForestDetector:
    """Same interface as IsolationForestDetector: fit, score, set_quantile, predict."""
    def __init__(self, quantile=0.96, seed=42, n_estimators=100, max_samples=256, columns=None):
        self.quantile, self.seed, self.n_estimators, self.max_samples, self.columns = quantile, seed, n_estimators, max_samples, columns
        self._train_scores, self.threshold = None, None

    def _x(self, feats):
        cols = self.columns or list(feats.columns)
        return (feats[cols].values.astype(float) - self.mu) / self.sd

    def fit(self, train_feats):
        rng = np.random.default_rng(self.seed)
        cols = self.columns or list(train_feats.columns)
        raw = train_feats[cols].values.astype(float)
        self.mu, self.sd = raw.mean(axis=0), raw.std(axis=0) + 1e-9
        X = (raw - self.mu) / self.sd
        psi = min(self.max_samples, len(X))
        self.psi = psi
        depth = int(np.ceil(np.log2(psi)))
        ext = X.shape[1] - 1                       # fully extended: every coordinate of the normal vector is used
        self.trees = [_Tree(X[rng.choice(len(X), psi, replace=False)], rng, depth, ext) for _ in range(self.n_estimators)]
        self._train_scores = self.score(train_feats).values
        self.set_quantile(self.quantile)
        return self

    def set_quantile(self, quantile):
        self.quantile = quantile
        self.threshold = float(np.quantile(self._train_scores, quantile))

    def score(self, feats):
        X = self._x(feats)
        mean_path = np.mean([t.path_lengths(X) for t in self.trees], axis=0)
        return pd.Series(2.0 ** (-mean_path / _c(self.psi)), index=feats.index)

    def predict(self, feats):
        return (self.score(feats) > self.threshold).astype(int)
