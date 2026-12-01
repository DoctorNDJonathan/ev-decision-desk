import streamlit as st
import config as C
from rounds import common as U


def render(s):
    st.caption("EV DECISION DESK · A PYTHON SIMULATOR FOR ANALYTICS DECISIONS")
    st.title("Your first week as an analyst")
    st.markdown(f"""
**Voltway Motors**, an EV dealership in Bengaluru, has a list of new leads. Each lead offered a
**home test drive with a voucher** costs **{U.inr(C.COST_PER_CALL)}**. Each lead who then buys an EV earns
the dealer **{U.inr(C.MARGIN_PER_SALE)}** in margin.

Your manager asks one question: **which leads should we call next month?**

You have this quarter's data on {len(U.load()[0]):,} past leads. You will make six decisions, the same ones
a working analyst makes, and Python will run every choice for real. Next month's results stay hidden
until the end.
""")
    c1, c2, c3 = st.columns(3)
    c1.metric("Margin per EV sold", U.inr(C.MARGIN_PER_SALE))
    c2.metric("Cost per lead called", U.inr(C.COST_PER_CALL))
    c3.metric("Leads next month", f"{len(U.load()[1]):,}")
    st.caption("Money values are illustrative assumptions. Lead data: Kaggle Playground Series S6E9 (sample).")

    st.markdown("**The six rounds:** 1 Understand the data · 2 Prepare it · 3 Choose features · "
                "4 Choose a model · 5 Set the decision threshold · 6 Deploy and present.")
    st.markdown("You get **two scores**: the profit your decisions earn next month, and a decision-quality score "
                "out of 12. A good process and a lucky outcome are not the same thing.")
    s.decisions["name"] = st.text_input("Your name or team (optional, appears on your notebook)", key="r0_name")

    with st.expander("Instructor notes"):
        if st.text_input("Passcode", type="password", key="instr") == C.INSTRUCTOR_CODE:
            st.markdown("""Planted traps: (1) `Followup_Calls_Logged` is leakage, blank next month;
(2) majority-class baseline is 82.5% accurate and earns ₹0; (3) profit-optimal threshold is ~0.2, not 0.5;
(4) income is missing not at random (3% of buyers, 25% of non-buyers). See docs/verified_numbers.md.""")
    U.next_button("Start Round 1")
