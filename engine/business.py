"""Turns model probabilities into business outcomes (INR)."""
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix
import config as C


def confusion(y_true, proba, t):
    y_pred = (np.asarray(proba) >= t).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return dict(tn=int(tn), fp=int(fp), fn=int(fn), tp=int(tp))


def profit_from_counts(tp, fp):
    """Each call costs COST_PER_CALL; each buyer called earns MARGIN_PER_SALE."""
    return tp * (C.MARGIN_PER_SALE - C.COST_PER_CALL) - fp * C.COST_PER_CALL


def profit_at_threshold(y_true, proba, t):
    m = confusion(y_true, proba, t)
    return profit_from_counts(m["tp"], m["fp"])


def profit_curve(y_true, proba):
    grid = np.round(np.arange(0.02, 0.99, 0.01), 2)
    return pd.DataFrame({"threshold": grid,
                         "profit": [profit_at_threshold(y_true, proba, t) for t in grid]})


def elkan_threshold():
    """Elkan (2001): call when P(buy) > C_FP / (C_FP + C_FN) = cost / margin."""
    c_fp = C.COST_PER_CALL
    c_fn = C.MARGIN_PER_SALE - C.COST_PER_CALL
    return c_fp / (c_fp + c_fn)


def profit_top_k(y_true, proba, k):
    """Budget-constrained campaign: call the k highest-probability leads."""
    order = np.argsort(-np.asarray(proba))[:k]
    tp = int(np.asarray(y_true)[order].sum())
    return profit_from_counts(tp, k - tp)
