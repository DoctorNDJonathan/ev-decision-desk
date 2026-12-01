"""Round 1 chart menu. Labels are neutral on purpose: students judge usefulness themselves."""
import plotly.express as px
import config as C
from rounds.common import COL, plotly_layout

MENU = {
    "class_balance": "How many leads bought?",
    "buy_by_subsidy": "Buy rate: subsidy available vs not",
    "concern_by_outcome": "Environmental concern: buyers vs non-buyers",
    "missing_income_by_outcome": "Buy rate: income filled in vs left blank",
    "age_by_outcome": "Age: buyers vs non-buyers",
    "buy_by_gender": "Buy rate by gender",
    "buy_by_car_type": "Buy rate by current car type",
    "buy_by_city": "Buy rate by city type",
}


def _rate(df, by, title):
    g = df.groupby(by)[C.TARGET].mean().reset_index()
    g[by] = g[by].astype(str)
    fig = px.bar(g, x=by, y=C.TARGET, title=title, text_auto=".1%", color_discrete_sequence=[COL["teal"]])
    fig.update_yaxes(tickformat=".0%", title="Buy rate")
    return plotly_layout(fig)


def make(key, df):
    t = MENU[key]
    lab = df[C.TARGET].map({0: "Did not buy", 1: "Bought"})
    if key == "class_balance":
        s = lab.value_counts(normalize=True).reset_index()
        s.columns = ["Outcome", "Share"]
        fig = px.bar(s, x="Outcome", y="Share", title=t, text_auto=".1%", color_discrete_sequence=[COL["teal"]])
        fig.update_yaxes(tickformat=".0%")
        return plotly_layout(fig)
    if key == "concern_by_outcome":
        return plotly_layout(px.box(df.assign(Outcome=lab), x="Outcome", y="Environmental_Concern_Level",
                                    title=t, color_discrete_sequence=[COL["teal"]]))
    if key == "age_by_outcome":
        return plotly_layout(px.histogram(df.assign(Outcome=lab), x="Age", color="Outcome", barmode="overlay",
                                          histnorm="percent", title=t,
                                          color_discrete_sequence=[COL["muted"], COL["teal"]]))
    if key == "missing_income_by_outcome":
        d = df.assign(Income=df[C.MNAR_COL].isna().map({True: "Left blank", False: "Filled in"}))
        return _rate(d, "Income", t)
    by = {"buy_by_subsidy": "Subsidy_Available", "buy_by_gender": "Gender",
          "buy_by_car_type": "Current_Car_Type", "buy_by_city": "City_Type"}[key]
    return _rate(df, by, t)
