import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import config as C
from content import code_snippets as S, debriefs as D
from engine import business as B, scoring
from rounds import common as U


def render(s):
    U.header(5, "Set the decision threshold",
             "Your model gives every lead a probability of buying. Above what probability should the dealer call? "
             "Move the slider and watch validation profit.")
    r = U.run(s.decisions)
    locked = U.is_locked("r5")
    t = st.slider("Call leads whose probability of buying is at least…", 0.05, 0.95, 0.50, 0.01,
                  key="r5_t", disabled=locked)
    m = r.confusion("val", t)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Leads called", m["tp"] + m["fp"])
    c2.metric("Buyers reached", m["tp"])
    c3.metric("Buyers missed", m["fn"])
    c4.metric("Validation profit", U.inr(B.profit_from_counts(m["tp"], m["fp"])))
    with st.expander("Confusion matrix"):
        st.table(pd.DataFrame({"Predicted: call": [m["tp"], m["fp"]], "Predicted: skip": [m["fn"], m["tn"]]},
                              index=["Actually bought", "Did not buy"]))
    if locked:
        curve = r.val_curve()
        fig = go.Figure(go.Scatter(x=curve.threshold, y=curve.profit / 1e5, mode="lines",
                                   line=dict(color=U.COL["teal"], width=2), name="Profit"))
        fig.add_vline(x=s.decisions["threshold"], line_dash="dash", line_color=U.COL["accent"],
                      annotation_text="your choice", annotation_position="top left")
        fig.add_vline(x=B.elkan_threshold(), line_dash="dot", line_color=U.COL["muted"],
                      annotation_text="cost ÷ margin", annotation_position="bottom right")
        fig.update_layout(title="Validation profit by threshold", xaxis_title="Threshold",
                          yaxis_title="Profit (₹ lakh)")
        st.plotly_chart(U.plotly_layout(fig, height=360), width="stretch")
    if not U.lock_button("r5", {"threshold": t}):
        return
    best = r.best_val_threshold()
    st.metric("Decision quality this round", f"{scoring.r5_threshold(s.decisions['threshold'], best)} / 2",
              help=f"Profit-best threshold on validation: {best:.2f}")
    U.show_code(S.r5(s.decisions["threshold"]))
    U.debrief(D.R5.format(best=best, chosen=s.decisions["threshold"]))
    U.next_button("Deploy to next month")
