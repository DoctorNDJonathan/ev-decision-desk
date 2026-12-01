import streamlit as st
import config as C
from content import code_snippets as S, debriefs as D
from engine import data, scoring
from rounds import common as U

OPTIONS = {
    "drop_rows": "Drop the rows with missing values",
    "mean": "Fill blanks with the column mean",
    "median": "Fill blanks with the column median",
    "median_plus_flag": "Fill with the median and add a \"was missing\" flag",
}


def render(s):
    U.header(2, "Prepare the data",
             "Some leads skipped questions on the enquiry form. How will you handle the gaps?")
    train, _ = U.load()
    miss = train.drop(columns=[C.ID_COL, C.TARGET]).isna().mean()
    miss = miss[miss > 0].rename("Share missing").to_frame()
    st.dataframe(miss.map(lambda v: f"{v:.1%}"), width="content")
    locked = U.is_locked("r2")
    choice = st.radio("Your treatment", list(OPTIONS), format_func=OPTIONS.get, key="r2_choice",
                      disabled=locked, index=None)
    if not U.lock_button("r2", {"missing": choice}, disabled=choice is None):
        return
    tr, _ = data.validation_split(train)
    blank = train[C.MNAR_COL].isna()
    U.show_code(S.r2(s.decisions["missing"]))
    st.metric("Decision quality this round", f"{scoring.r2_missing(s.decisions['missing'])} / 2")
    U.debrief(D.R2.format(miss_rate=train.loc[blank, C.TARGET].mean(),
                          fill_rate=train.loc[~blank, C.TARGET].mean(),
                          dropped=int(tr[C.MNAR_COL].isna().sum())))
    U.next_button()
