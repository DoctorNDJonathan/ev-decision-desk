"""EV Decision Desk — entry point. Run locally with:  streamlit run app.py"""
import streamlit as st
from rounds import common as U
from rounds import r0_brief, r1_understand, r2_prepare, r3_features, r4_model, r5_threshold, r6_deploy

ROUNDS = [r0_brief, r1_understand, r2_prepare, r3_features, r4_model, r5_threshold, r6_deploy]

st.set_page_config(page_title="EV Decision Desk", page_icon=":material/electric_car:", layout="wide")
st.markdown(U.STYLE, unsafe_allow_html=True)

if "round" not in st.session_state:
    st.session_state.round = 0
    st.session_state.decisions = {}
    st.session_state.locked = {}

with st.sidebar:
    st.markdown("### EV Decision Desk")
    st.caption("Profit-driven analytics decisions in Python")
    st.progress(st.session_state.round / (len(ROUNDS) - 1))
    for i, name in enumerate(U.ROUND_NAMES):
        mark = "✓" if i < st.session_state.round else ("▶" if i == st.session_state.round else "·")
        st.markdown(f"{mark} {i}. {name}" if i else f"{mark} Brief")
    st.divider()
    st.caption("Built for PromptEd 2026 · MIT licence · Nikhil D Jonathan, XIME Bengaluru")

ROUNDS[st.session_state.round].render(st.session_state)
