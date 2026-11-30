"""Every number the app or the notes quote must reproduce here (docs/verified_numbers.json)."""
import json
from pathlib import Path
import pytest
import config as C
from engine import business as B, simulate, scoring
from content import code_snippets as S

V = json.loads((Path(__file__).resolve().parents[1] / "docs/verified_numbers.json").read_text())["models"]
CLEAN = [f for f in simulate.ALL_FEATURES if f != C.LEAK_COL]


def test_elkan_threshold_is_cost_over_margin():
    assert B.elkan_threshold() == pytest.approx(C.COST_PER_CALL / C.MARGIN_PER_SALE) == pytest.approx(0.25)


def test_profit_arithmetic():
    assert B.profit_from_counts(10, 5) == 10 * 36_000 - 5 * 12_000


@pytest.fixture(scope="module")
def clean():
    return simulate.run({"model": "logistic", "missing": "median", "features": CLEAN})


def test_baseline_has_high_accuracy_and_zero_profit():
    r = simulate.run({"model": "baseline", "features": CLEAN})
    assert r.accuracy("next") == pytest.approx(V["baseline_clean"]["next_acc_05"], abs=1e-4)
    assert r.profit("next", 0.5) == 0


def test_logistic_clean_matches_verified(clean):
    v = V["logistic_clean"]
    assert clean.profit("next", 0.5) == v["next_profit_05"]
    assert clean.best_val_threshold() == v["best_threshold_val"]
    assert clean.profit("next", 0.25) == v["next_profit_elkan"]


def test_leakage_looks_great_then_fails():
    r = simulate.run({"model": "logistic", "features": CLEAN + [C.LEAK_COL]})
    v = V["logistic_leak"]
    assert r.accuracy("val") == pytest.approx(v["val_acc_05"], abs=1e-4)
    assert r.profit("next", 0.5) == v["next_profit_05"]
    assert r.profit("next", 0.5) < 0.1 * V["logistic_clean"]["next_profit_05"]


def test_missing_flag_beats_median():
    r = simulate.run({"model": "logistic", "missing": "median_plus_flag", "features": CLEAN})
    assert r.profit("next", 0.25) == V["logistic_clean_median_plus_flag"]["next_profit_elkan"]
    assert r.profit("next", 0.25) > V["logistic_clean"]["next_profit_elkan"]


def test_drop_rows_leaves_leads_unscored():
    r = simulate.run({"model": "logistic", "missing": "drop_rows", "features": CLEAN})
    assert r.n_unscorable_next > 0


def test_rubric_total():
    d = dict(charts=["class_balance", "buy_by_subsidy", "age_by_outcome"], missing="median_plus_flag",
             features=CLEAN, model="logistic", threshold=0.22, ceo_chart="profit_vs_baseline")
    parts, total = scoring.total(d, best_val=0.21)
    assert total == 12 and len(parts) == 6


@pytest.mark.parametrize("missing", ["median", "median_plus_flag", "drop_rows"])
def test_snippets_reproduce_engine_profit(missing, tmp_path):
    """The code students download must give the same rupees the app showed them."""
    d = {"model": "forest", "missing": missing, "features": CLEAN, "threshold": 0.25}
    code = "\n".join([S.setup(), S.r2(missing), S.r3(CLEAN), S.r4("forest"), S.r5(0.25),
                      S.r6(0.25, missing)]).replace(S.DATA_URL, str(C.DATA_DIR))
    code += "\nRESULT = profit(nxt[target], p_next, 0.25)"
    ns = {}
    import matplotlib
    matplotlib.use("Agg")
    exec(code, ns)
    assert ns["RESULT"] == simulate.run(d).profit("next", 0.25)
