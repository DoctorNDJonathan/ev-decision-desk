import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from sklearn.metrics import roc_auc_score
import config as C
from content import code_snippets as S, debriefs as D
from engine import simulate
from rounds import common as U


@st.cache_data
def signal_strength(train):
    """Univariate AUC per feature (0.5 = no signal, 1.0 = perfect)."""
    y = train[C.TARGET]
    out = {}
    for f in simulate.ALL_FEATURES:
        x = train[f]
        if not pd.api.types.is_numeric_dtype(x):
            x = x.map(train.groupby(f)[C.TARGET].mean())
        x = x.fillna(x.median())
        a = roc_auc_score(y, x)
        out[f] = max(a, 1 - a)
    return pd.Series(out).sort_values()


def render(s):
    U.header(3, "Choose the features",
             "These are the columns in this quarter's file. The chart shows how strongly each one, on its own, "
             "separates buyers from non-buyers. Untick any column you don't want the model to use.")
    train, _ = U.load()
    sig = signal_strength(train)
    fig = px.bar(sig.reset_index(), x=0, y="index", orientation="h", color_discrete_sequence=[U.COL["teal"]],
                 labels={"0": "Signal strength (univariate AUC)", "index": ""})
    fig.update_xaxes(range=[0.45, 1.0])
    st.plotly_chart(U.plotly_layout(fig, height=420), width="stretch")
    locked = U.is_locked("r3")
    feats = st.multiselect("Features the model may use", simulate.ALL_FEATURES,
                           default=simulate.ALL_FEATURES, key="r3_feats", disabled=locked)
    if not U.lock_button("r3", {"features": feats}, disabled=len(feats) == 0):
        return
    U.show_code(S.r3(s.decisions["features"]))
    st.success(f"Locked: {len(s.decisions['features'])} features. The consequences show up in later rounds.")
    U.debrief(D.R3)
    U.next_button()
