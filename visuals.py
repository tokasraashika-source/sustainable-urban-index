import plotly.express as px
import pandas as pd


def plot_top_states_bar(df: pd.DataFrame, top_n: int = 10):
    chart_df = df.nlargest(top_n, "Sustainability_Index").copy()

    fig = px.bar(
        chart_df,
        x="Sustainability_Index",
        y="State",
        orientation="h",
        title=f"Top {top_n} States by Sustainability Index",
        text="Sustainability_Index",
    )

    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")

    return fig


def plot_bottom_states_bar(df: pd.DataFrame, bottom_n: int = 10):
    chart_df = df.nsmallest(bottom_n, "Sustainability_Index").copy()

    fig = px.bar(
        chart_df,
        x="Sustainability_Index",
        y="State",
        orientation="h",
        title=f"Bottom {bottom_n} States by Sustainability Index",
        text="Sustainability_Index",
    )

    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")

    return fig


def plot_score_distribution(df: pd.DataFrame):
    fig = px.histogram(
        df,
        x="Sustainability_Index",
        nbins=15,
        title="Distribution of Sustainability Index",
    )
    return fig
def plot_state_profile_bar(state_row: pd.Series):
    metric_cols = [
        col for col in state_row.index
        if col not in ["State", "Sustainability_Index", "Rank"]
    ]

    chart_df = pd.DataFrame({
        "Metric": metric_cols,
        "Value": [state_row[col] for col in metric_cols]
    })

    fig = px.bar(
        chart_df,
        x="Metric",
        y="Value",
        title=f"Indicator Profile: {state_row['State']}",
        text="Value",
    )

    fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
    return fig