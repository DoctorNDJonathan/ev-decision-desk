import pandas as pd
import streamlit as st
from content import code_snippets as S, debriefs as D
from engine import scoring
from rounds import common as U

MODELS = {
    "baseline": "Baseline: predict that nobody buys",
    "logistic": "Logistic regression",
    "tree": "Decision tree",
    "forest": "Random forest (200 trees)",
}


def render(s):
    U.header(4, "Choose a model",
             "Your manager wants \"the most accurate model\". Pick one and see how it scores on the 25% of this "
             "quarter's leads held back for validation.")
    locked = U.is_locked("r4")
    kind = st.radio("Model", list(MODELS), format_func=MODELS.get, key="r4_kind", disabled=locked, index=None)
    depth = 4
    if kind == "tree":
        depth = st.slider("Maximum tree depth", 1, 12, 4, key="r4_depth", disabled=locked)
    if not U.lock_button("r4", {"model": kind, "depth": depth}, disabled=kind is None):
        return
    d = s.decisions
    mine, base = U.run(d), U.run({**d, "model": "baseline"})
    rows = []
    for name, r in [("Your model: " + MODELS[d["model"]], mine), ("Baseline: nobody buys", base)]:
        rows.append({"Model": name, "Accuracy at 0.5": f"{r.accuracy('val'):.1%}", "AUC": f"{r.val_auc():.3f}",
                     "Validation profit at 0.5": U.inr(r.profit("val", 0.5)),
                     "Leads called": r.confusion("val", 0.5)["tp"] + r.confusion("val", 0.5)["fp"]})
    st.dataframe(pd.DataFrame(rows).set_index("Model"), width="stretch")
    U.show_code(S.r4(d["model"], d["depth"]))
    st.metric("Decision quality this round", f"{scoring.r4_model(d['model'], d['depth'])} / 2")
    U.debrief(D.R4.format(base_acc=base.accuracy("val")))
    U.next_button()
