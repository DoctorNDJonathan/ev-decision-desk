"""Shared UI helpers: money formatting, cached runs, round header, lock / next buttons."""
import streamlit as st
import config as C
from engine import data, simulate

COL = dict(accent="#B5562F", teal="#25707B", moss="#3F6F4B", ochre="#E0A231",
           danger="#B23A22", ink="#221B15", muted="#857259", grid="#E3D6C1", card="#FFFDF9")
ROUND_NAMES = ["Brief", "Understand", "Prepare", "Features", "Model", "Threshold", "Deploy"]
CLEAN = [f for f in simulate.ALL_FEATURES if f != C.LEAK_COL]


def inr(x):
    sign = "−" if x < 0 else ""
    x = abs(x)
    if x >= 1e7:
        return f"{sign}₹{x / 1e7:.2f} crore"
    if x >= 1e5:
        return f"{sign}₹{x / 1e5:.1f} lakh"
    return f"{sign}₹{x:,.0f}"


@st.cache_data
def load():
    return data.load()


@st.cache_resource(max_entries=128, show_spinner="Training the model…")
def _run(key):
    d = {k: (list(v) if isinstance(v, tuple) else v) for k, v in key}
    return simulate.run(d)


def run(dec):
    """Run the engine on the decisions that affect the model; cached across all students."""
    keep = ("missing", "features", "model", "depth")
    key = tuple(sorted((k, tuple(v) if isinstance(v, list) else v) for k, v in dec.items() if k in keep))
    return _run(key)


def plotly_layout(fig, height=320, **kw):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=40, b=10), paper_bgcolor=COL["card"],
                      plot_bgcolor=COL["card"], font=dict(color=COL["ink"]), **kw)
    fig.update_xaxes(gridcolor=COL["grid"])
    fig.update_yaxes(gridcolor=COL["grid"])
    return fig


STYLE = """<style>
[class*="st-key-debrief_"] { background: #EBF4F5; border-color: #A0C9CF !important; }
[data-testid="stMetricValue"] { font-weight: 600; }
</style>"""


def header(i, title, situation):
    st.caption(f"ROUND {i} OF 6 · {ROUND_NAMES[i].upper()}" if i else "BRIEFING")
    st.header(title)
    st.markdown(situation)


def is_locked(r):
    return st.session_state.locked.get(r, False)


def lock_button(r, decisions, disabled=False, label="Lock decision"):
    """Stores the decisions and freezes the round. Returns True once locked."""
    if is_locked(r):
        return True
    if st.button(label, type="primary", disabled=disabled, key=f"lock_{r}"):
        st.session_state.decisions.update(decisions)
        st.session_state.locked[r] = True
        st.rerun()
    return False


def show_code(code):
    with st.expander("Show me the code", icon=":material/code:"):
        st.code(code, language="python")


def debrief(md):
    st.subheader("Debrief")
    with st.container(border=True, key=f"debrief_{st.session_state.round}"):
        st.markdown(md)


def next_button(label="Next round"):
    if st.button(label, type="primary", key=f"next_{st.session_state.round}"):
        st.session_state.round += 1
        st.rerun()
