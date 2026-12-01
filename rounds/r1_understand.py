import streamlit as st
from content import code_snippets as S, debriefs as D
from engine import scoring
from rounds import common as U, charts


def render(s):
    U.header(1, "Understand the data",
             "You have time to study **three** charts before the planning meeting. Which three?")
    train, _ = U.load()
    locked = U.is_locked("r1")
    pick = st.multiselect("Choose exactly three charts", list(charts.MENU), format_func=charts.MENU.get,
                          max_selections=3, key="r1_pick", disabled=locked)
    if not U.lock_button("r1", {"charts": pick}, disabled=len(pick) != 3):
        return
    cols = st.columns(3)
    for col, key in zip(cols, s.decisions["charts"]):
        col.plotly_chart(charts.make(key, train), width="stretch")
    U.show_code(S.setup() + "\n\n" + S.r1(s.decisions["charts"]))
    pts = scoring.r1_charts(s.decisions["charts"])
    st.metric("Decision quality this round", f"{pts} / 2")
    U.debrief(D.R1)
    U.next_button()
