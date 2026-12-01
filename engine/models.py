"""Model factory. Every model is a pipeline, so preparation choices travel with it."""
from sklearn.compose import make_column_transformer, make_column_selector
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier
import config as C

MISSING_OPTIONS = {
    "median": dict(strategy="median", add_indicator=False),
    "mean": dict(strategy="mean", add_indicator=False),
    "median_plus_flag": dict(strategy="median", add_indicator=True),
}


def build_model(kind, depth=4, missing="median"):
    numeric = make_pipeline(SimpleImputer(**MISSING_OPTIONS[missing]), StandardScaler())
    prep = make_column_transformer(
        (numeric, make_column_selector(dtype_include="number")),
        (OneHotEncoder(handle_unknown="ignore"), make_column_selector(dtype_exclude="number")),  # text columns (object or pandas 3 "str")
    )
    est = {
        "baseline": DummyClassifier(strategy="most_frequent"),
        "logistic": LogisticRegression(max_iter=2000),
        "tree": DecisionTreeClassifier(max_depth=depth, min_samples_leaf=50, random_state=C.SEED),
        "forest": RandomForestClassifier(n_estimators=200, min_samples_leaf=20,
                                         n_jobs=-1, random_state=C.SEED),
    }[kind]
    return make_pipeline(prep, est)
