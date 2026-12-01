"""Decision-quality rubric: up to 2 points per round, 12 in total.
Separate from profit, so students see that a good outcome can follow a weak process and vice versa."""
import config as C

USEFUL_CHARTS = {"class_balance", "buy_by_subsidy", "concern_by_outcome", "missing_income_by_outcome"}
CEO_CHART_POINTS = {"profit_vs_baseline": 2, "profit_curve": 2, "confusion_matrix": 1, "roc_curve": 0}


def r1_charts(charts):
    useful = set(charts) & USEFUL_CHARTS
    return 2 if "class_balance" in useful and len(useful) >= 2 else (1 if useful else 0)


def r2_missing(choice):
    return {"median_plus_flag": 2, "median": 1, "mean": 1, "drop_rows": 0}[choice]


def r3_features(features):
    return 0 if C.LEAK_COL in features else 2


def r4_model(kind, depth=4):
    if kind == "baseline":
        return 0
    if kind == "tree" and (depth <= 2 or depth >= 10):
        return 1
    return 2


def r5_threshold(chosen, best_val):
    """Full marks near the validation profit peak OR near Elkan's cost / margin rule: both are defensible."""
    from engine.business import elkan_threshold
    gap = min(abs(chosen - best_val), abs(chosen - elkan_threshold()))
    return 2 if gap <= 0.05 else (1 if gap <= 0.10 else 0)


def r6_chart(chart):
    return CEO_CHART_POINTS[chart]


def total(d, best_val):
    parts = {
        "Understand": r1_charts(d["charts"]),
        "Prepare": r2_missing(d["missing"]),
        "Features": r3_features(d["features"]),
        "Model": r4_model(d["model"], d.get("depth", 4)),
        "Threshold": r5_threshold(d["threshold"], best_val),
        "Present": r6_chart(d["ceo_chart"]),
    }
    return parts, sum(parts.values())
