"""The Python shown in each round's "Show me the code" panel and written into the
student's downloadable notebook. Each snippet runs on its own in Colab, in order,
and mirrors what engine/ actually did for that choice."""

DATA_URL = "https://raw.githubusercontent.com/DoctorNDJonathan/ev-decision-desk/main/data"


def setup():
    return f'''import pandas as pd, numpy as np
import matplotlib.pyplot as plt, seaborn as sns
from sklearn.model_selection import train_test_split

df = pd.read_csv("{DATA_URL}/train.csv")
target = "Will_Buy_EV"
MARGIN, COST = 48_000, 12_000   # INR per sale, INR per lead (assumptions)
train, valid = train_test_split(df, test_size=0.25, stratify=df[target], random_state=42)
print(df.shape, "buy rate:", round(df[target].mean(), 3))'''


CHART_CODE = {
    "class_balance": 'df[target].value_counts(normalize=True).plot.bar(title="Share of leads who bought")',
    "buy_by_subsidy": 'df.groupby("Subsidy_Available")[target].mean().plot.bar(title="Buy rate by subsidy")',
    "concern_by_outcome": 'sns.boxplot(data=df, x=target, y="Environmental_Concern_Level")',
    "missing_income_by_outcome": 'df.groupby(df["Annual_Income_USD"].isna())[target].mean().plot.bar(title="Buy rate: income missing?")',
    "age_by_outcome": 'sns.histplot(data=df, x="Age", hue=target, element="step")',
    "buy_by_gender": 'df.groupby("Gender")[target].mean().plot.bar(title="Buy rate by gender")',
    "buy_by_car_type": 'df.groupby("Current_Car_Type")[target].mean().plot.bar(title="Buy rate by current car")',
    "buy_by_city": 'df.groupby("City_Type")[target].mean().plot.bar(title="Buy rate by city type")',
}


def r1(charts):
    return "\n".join(f"{CHART_CODE[c]}\nplt.show()" for c in charts)


def r2(missing):
    if missing == "drop_rows":
        return '''train = train.dropna(subset=["Annual_Income_USD"])   # rows with blank income removed
print("rows left:", len(train), "| buy rate now:", round(train[target].mean(), 3))
impute = dict(strategy="median", add_indicator=False)
# Note: next month, leads with blank income cannot be scored, so they are never called.'''
    flag = missing == "median_plus_flag"
    strategy = "mean" if missing == "mean" else "median"
    return f'''print(train.isna().mean().round(3))   # share missing per column
impute = dict(strategy="{strategy}", add_indicator={flag})   # add_indicator adds a "was missing" column'''


def r3(features):
    return f'''features = {features!r}
X_train, y_train = train[features], train[target]
X_valid, y_valid = valid[features], valid[target]'''


def r4(kind, depth=4):
    est = {
        "baseline": 'DummyClassifier(strategy="most_frequent")',
        "logistic": "LogisticRegression(max_iter=2000)",
        "tree": f"DecisionTreeClassifier(max_depth={depth}, min_samples_leaf=50, random_state=42)",
        "forest": "RandomForestClassifier(n_estimators=200, min_samples_leaf=20, random_state=42)",
    }[kind]
    return f'''from sklearn.compose import make_column_transformer, make_column_selector
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, roc_auc_score

prep = make_column_transformer(
    (make_pipeline(SimpleImputer(**impute), StandardScaler()), make_column_selector(dtype_include="number")),
    (OneHotEncoder(handle_unknown="ignore"), make_column_selector(dtype_exclude="number")))
model = make_pipeline(prep, {est}).fit(X_train, y_train)
p_valid = model.predict_proba(X_valid)[:, 1]
print("accuracy at 0.5:", round(accuracy_score(y_valid, p_valid >= 0.5), 3))
print("AUC:", round(roc_auc_score(y_valid, p_valid), 3))'''


def r5(threshold):
    return f'''from sklearn.metrics import confusion_matrix

def profit(y, p, t):
    tn, fp, fn, tp = confusion_matrix(y, (p >= t).astype(int), labels=[0, 1]).ravel()
    return tp * (MARGIN - COST) - fp * COST

grid = np.round(np.arange(0.02, 0.99, 0.01), 2)
curve = pd.Series([profit(y_valid, p_valid, t) for t in grid], index=grid)
curve.plot(title="Validation profit (INR) by threshold"); plt.axvline({threshold}, ls="--"); plt.show()
print("my threshold {threshold}:", profit(y_valid, p_valid, {threshold}))
print("best threshold:", curve.idxmax(), "| Elkan rule COST/MARGIN =", COST / MARGIN)'''


def r6(threshold, missing="median"):
    skip = ('\np_next[nxt["Annual_Income_USD"].isna().to_numpy()] = 0   # unscorable leads are not called'
            if missing == "drop_rows" else "")
    return f'''nxt = pd.read_csv("{DATA_URL}/next_month.csv")   # the leads you had to decide on
p_next = model.predict_proba(nxt[features])[:, 1]{skip}
calls = p_next >= {threshold}
print("leads called:", calls.sum(), "| profit next month:", profit(nxt[target], p_next, {threshold}))'''
