"""Headless click-through of all seven screens (streamlit.testing)."""
import pytest
from streamlit.testing.v1 import AppTest
import config as C
from engine import simulate

ALL = simulate.ALL_FEATURES
CLEAN = [f for f in ALL if f != C.LEAK_COL]


def walk(features, missing, model, threshold, charts, ceo):
    at = AppTest.from_file(str(C.ROOT / "app.py"), default_timeout=120).run()
    at.button(key="next_0").click().run()
    at.multiselect(key="r1_pick").set_value(charts).run()
    at.button(key="lock_r1").click().run(); at.button(key="next_1").click().run()
    at.radio(key="r2_choice").set_value(missing).run()
    at.button(key="lock_r2").click().run(); at.button(key="next_2").click().run()
    at.multiselect(key="r3_feats").set_value(features).run()
    at.button(key="lock_r3").click().run(); at.button(key="next_3").click().run()
    at.radio(key="r4_kind").set_value(model).run()
    at.button(key="lock_r4").click().run(); at.button(key="next_4").click().run()
    at.slider(key="r5_t").set_value(threshold).run()
    at.button(key="lock_r5").click().run(); at.button(key="next_5").click().run()
    at.radio(key="r6_pick").set_value(ceo).run()
    at.button(key="lock_r6").click().run()
    assert not at.exception, at.exception
    return at


def metric(at, label):
    return next(m.value for m in at.metric if m.label == label)


def test_careful_analyst_path():
    at = walk(CLEAN, "median_plus_flag", "logistic", 0.25,
              ["class_balance", "buy_by_subsidy", "concern_by_outcome"], "profit_vs_baseline")
    assert metric(at, "Decision quality") == "12 / 12"
    assert metric(at, "Profit next month") == "₹1.77 crore"      # verified: 1,76,64,000


def test_leaky_default_path():
    at = walk(ALL, "drop_rows", "tree", 0.5,
              ["age_by_outcome", "buy_by_gender", "buy_by_city"], "roc_curve")
    assert metric(at, "Decision quality") == "2 / 12"
    assert any("Leakage" in e.value for e in at.error)
