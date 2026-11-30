"""One function runs a student's whole decision path; every round calls it.

decisions keys (filled in round by round):
  missing   : "drop_rows" | "median" | "mean" | "median_plus_flag"      (R2)
  features  : list of feature columns kept, may include the leak column  (R3)
  model     : "baseline" | "logistic" | "tree" | "forest"                (R4)
  depth     : int, tree depth                                            (R4)
  threshold : float in (0, 1)                                            (R5)
"""
from dataclasses import dataclass
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, roc_auc_score
import config as C
from engine import data, models, business as B

ALL_FEATURES = [c for c in pd.read_csv(C.TRAIN_CSV, nrows=1).columns if c not in (C.TARGET, C.ID_COL)]


@dataclass
class Result:
    val_y: np.ndarray
    val_p: np.ndarray
    next_y: np.ndarray
    next_p: np.ndarray
    n_train: int
    n_unscorable_next: int

    def val_auc(self):
        return float(roc_auc_score(self.val_y, self.val_p)) if np.ptp(self.val_p) > 0 else 0.5

    def next_auc(self):
        return float(roc_auc_score(self.next_y, self.next_p)) if np.ptp(self.next_p) > 0 else 0.5

    def accuracy(self, which="val", t=0.5):
        y, p = (self.val_y, self.val_p) if which == "val" else (self.next_y, self.next_p)
        return float(accuracy_score(y, p >= t))

    def val_curve(self):
        return B.profit_curve(self.val_y, self.val_p)

    def best_val_threshold(self):
        c = self.val_curve()
        return float(c.loc[c.profit.idxmax(), "threshold"])

    def profit(self, which="next", t=0.5):
        y, p = (self.val_y, self.val_p) if which == "val" else (self.next_y, self.next_p)
        return B.profit_at_threshold(y, p, t)

    def confusion(self, which="next", t=0.5):
        y, p = (self.val_y, self.val_p) if which == "val" else (self.next_y, self.next_p)
        return B.confusion(y, p, t)


def run(decisions, train=None, nxt=None):
    if train is None:
        train, nxt = data.load()
    tr, va = data.validation_split(train)
    feats = decisions.get("features", [f for f in ALL_FEATURES if f != C.LEAK_COL])
    missing = decisions.get("missing", "median")
    impute = "median" if missing == "drop_rows" else missing

    if missing == "drop_rows":
        tr = tr.dropna(subset=[C.MNAR_COL]) if C.MNAR_COL in feats else tr

    m = models.build_model(decisions.get("model", "logistic"), depth=decisions.get("depth", 4), missing=impute)
    m.fit(tr[feats], tr[C.TARGET])

    def score(df):
        p = np.zeros(len(df))
        ok = np.ones(len(df), bool)
        if missing == "drop_rows" and C.MNAR_COL in feats:
            ok = df[C.MNAR_COL].notna().to_numpy()  # rows we refuse to score are never called
        if ok.any():
            p[ok] = m.predict_proba(df.loc[ok, feats])[:, 1]
        return p, int((~ok).sum())

    vp, _ = score(va)
    np_, unscorable = score(nxt)
    return Result(va[C.TARGET].to_numpy(), vp, nxt[C.TARGET].to_numpy(), np_, len(tr), unscorable)
