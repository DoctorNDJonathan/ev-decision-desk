import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import config as C
from content import debriefs as D
from engine import business as B, notebook, scoring
from rounds import common as U

CEO = {
    "profit_vs_baseline": "A. Profit: your model vs calling nobody vs calling everyone",
    "profit_curve": "B. Profit at every threshold, your choice marked",
    "confusion_matrix": "C. Confusion matrix (counts)",
    "roc_curve": "D. ROC curve with AUC",
}


def ceo_figs(r, t):
    from sklearn.metrics import roc_auc_score, roc_curve
    y, p = r.next_y, r.next_p
    figs = {}
    vals = [B.profit_at_threshold(y, p, t), 0, B.profit_from_counts(int(y.sum()), int((y == 0).sum()))]
    f = go.Figure(go.Bar(x=["Your model", "Call nobody", "Call everyone"], y=[v / 1e5 for v in vals],
                         text=[U.inr(v) for v in vals], textposition="outside", cliponaxis=False,
                         marker_color=[U.COL["accent"], U.COL["muted"], U.COL["muted"]]))
    f.update_yaxes(title="Profit next month (₹ lakh)", zeroline=True, zerolinecolor=U.COL["ink"])
    figs["profit_vs_baseline"] = f
    c = B.profit_curve(y, p)
    f = go.Figure(go.Scatter(x=c.threshold, y=c.profit / 1e5, line=dict(color=U.COL["teal"], width=2)))
    f.add_vline(x=t, line_dash="dash", line_color=U.COL["accent"], annotation_text=f"your choice {t:.2f}")
    f.update_xaxes(title="Threshold"); f.update_yaxes(title="Profit (₹ lakh)")
    figs["profit_curve"] = f
    m = r.confusion("next", t)
    z = [[m["tp"], m["fn"]], [m["fp"], m["tn"]]]
    f = go.Figure(go.Heatmap(z=z, x=["Called", "Skipped"], y=["Bought", "Didn't buy"], text=z,
                             texttemplate="%{text:,}", textfont=dict(size=16), showscale=False,
                             colorscale=[[0, "#EBF4F5"], [1, "#438C97"]]))
    f.update_yaxes(autorange="reversed")
    figs["confusion_matrix"] = f
    fpr, tpr, _ = roc_curve(y, p)
    f = go.Figure([go.Scatter(x=[0, 1], y=[0, 1], line=dict(color=U.COL["grid"], dash="dot")),
                   go.Scatter(x=fpr, y=tpr, line=dict(color=U.COL["teal"], width=2))])
    f.add_annotation(x=0.6, y=0.25, text=f"AUC = {roc_auc_score(y, p):.3f}", showarrow=False, font=dict(size=15))
    f.update_xaxes(title="False positive rate"); f.update_yaxes(title="True positive rate")
    figs["roc_curve"] = f
    for k, fig in figs.items():
        U.plotly_layout(fig, height=300, title=CEO[k][3:], showlegend=False)
    return figs


def render(s):
    d = s.decisions
    U.header(6, "Deploy and present",
             f"Next month's **{len(U.load()[1]):,} leads** arrive. Your model scores them, and the dealer calls everyone "
             f"at or above your threshold of **{d['threshold']:.2f}**. Here is what happened.")
    r = U.run(d)
    t = d["threshold"]
    m = r.confusion("next", t)
    val_p, next_p = r.profit("val", t), r.profit("next", t)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Leads called", m["tp"] + m["fp"])
    c2.metric("Buyers reached", f"{m['tp']} of {m['tp'] + m['fn']}")
    c3.metric("Next-month profit", U.inr(next_p))
    c4.metric("Validation promised", U.inr(val_p * len(r.next_y) / len(r.val_y)),
              help="Validation profit scaled to next month's number of leads")
    if r.n_unscorable_next:
        st.warning(f"{r.n_unscorable_next} leads had blank income and could not be scored, so nobody called them.")
    leak = C.LEAK_COL in d["features"]
    (st.error if leak else st.success)(
        D.R6_LEAK.format(val_profit=U.inr(val_p * len(r.next_y) / len(r.val_y)), next_profit=U.inr(next_p))
        if leak else D.R6_CLEAN)

    st.subheader("One slide for the CEO")
    st.markdown("The CEO has two minutes and one question: *should we fund this campaign?* Pick the chart you'd show.")
    figs = ceo_figs(r, t)
    cols = st.columns(2)
    for i, k in enumerate(CEO):
        cols[i % 2].plotly_chart(figs[k], width="stretch", key=f"ceo_{k}")
    locked = U.is_locked("r6")
    pick = st.radio("Your slide", list(CEO), format_func=CEO.get, key="r6_pick", disabled=locked, index=None)
    if not U.lock_button("r6", {"ceo_chart": pick}, disabled=pick is None, label="Lock and see my scorecard"):
        return

    st.divider()
    st.header("Your scorecard")
    parts, total = scoring.total(d, r.best_val_threshold())
    best_possible = B.profit_from_counts(int(r.next_y.sum()), 0)
    a, b = st.columns(2)
    a.metric("Profit next month", U.inr(next_p), help=f"Perfect foresight would earn {U.inr(best_possible)}")
    b.metric("Decision quality", f"{total} / 12")
    st.dataframe(pd.DataFrame({"Round": list(parts), "Points (of 2)": list(parts.values())}).set_index("Round").T,
                 width="stretch")
    st.markdown("**Discuss:** Where did your process and your profit disagree? Which single decision moved "
                "the rupees most?")
    st.download_button("Download my decision notebook (.ipynb)", notebook.build(d), "my_ev_decisions.ipynb",
                       mime="application/x-ipynb+json", type="primary", icon=":material/download:")
    st.caption("Open it in Google Colab (File → Upload notebook). Fill in the 'Why' lines before class.")
    if st.button("Start again"):
        for k in list(st.session_state):
            del st.session_state[k]
        st.rerun()
