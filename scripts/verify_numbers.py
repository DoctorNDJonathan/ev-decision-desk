"""Phase 1 verification: every number the app or notes will quote is computed here.
Writes docs/verified_numbers.json (for tests) and prints a readable summary."""
import json, sys
from pathlib import Path
import numpy as np
from sklearn.metrics import roc_auc_score, accuracy_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config as C
from engine import data, models, business as B

train, nxt = data.load()
tr, va = data.validation_split(train)
y_tr, y_va, y_nx = tr[C.TARGET], va[C.TARGET], nxt[C.TARGET]
out = {"rows": {"train": len(train), "validation": len(va), "next_month": len(nxt)},
       "buy_rate": {"train": round(train[C.TARGET].mean(), 4), "next_month": round(y_nx.mean(), 4)},
       "elkan_threshold": B.elkan_threshold(),
       "call_everyone_profit_next": B.profit_from_counts(int(y_nx.sum()), int((y_nx == 0).sum()))}

def run(kind, leak, missing="median", depth=4):
    m = models.build_model(kind, depth=depth, missing=missing)
    m.fit(data.features(tr, drop_leak=not leak), y_tr)
    pv = m.predict_proba(data.features(va, drop_leak=not leak))[:, 1]
    pn = m.predict_proba(data.features(nxt, drop_leak=not leak))[:, 1]
    curve = B.profit_curve(y_va, pv)
    t_best = float(curve.loc[curve.profit.idxmax(), "threshold"])
    r = dict(
        val_auc=round(roc_auc_score(y_va, pv), 4) if kind != "baseline" else 0.5,
        next_auc=round(roc_auc_score(y_nx, pn), 4) if kind != "baseline" else 0.5,
        val_acc_05=round(accuracy_score(y_va, pv >= 0.5), 4),
        next_acc_05=round(accuracy_score(y_nx, pn >= 0.5), 4),
        next_profit_05=B.profit_at_threshold(y_nx, pn, 0.5),
        best_threshold_val=t_best,
        next_profit_best=B.profit_at_threshold(y_nx, pn, t_best),
        next_profit_elkan=B.profit_at_threshold(y_nx, pn, B.elkan_threshold()),
        next_calls_elkan=int((pn >= B.elkan_threshold()).sum()),
    )
    return r

res = {}
for kind in ["baseline", "logistic", "tree", "forest"]:
    res[f"{kind}_clean"] = run(kind, leak=False)
for kind in ["logistic", "tree", "forest"]:
    res[f"{kind}_leak"] = run(kind, leak=True)
for miss in ["mean", "median_plus_flag"]:
    res[f"logistic_clean_{miss}"] = run("logistic", leak=False, missing=miss)
for d in [2, 3, 6, 10]:
    res[f"tree_clean_depth{d}"] = run("tree", leak=False, depth=d)
out["models"] = res
Path("docs/verified_numbers.json").write_text(json.dumps(out, indent=2))

print(json.dumps({k: v for k, v in out.items() if k != "models"}, indent=1))
print(f"{'model':32s} valAUC nextAUC valAcc nextAcc  profit@0.5   t*   profit@t*  profit@elkan calls")
for k, r in res.items():
    print(f"{k:32s} {r['val_auc']:.3f}  {r['next_auc']:.3f}  {r['val_acc_05']:.3f}  {r['next_acc_05']:.3f} "
          f"{r['next_profit_05']:>11,} {r['best_threshold_val']:.2f} {r['next_profit_best']:>11,} "
          f"{r['next_profit_elkan']:>11,} {r['next_calls_elkan']:>5}")
