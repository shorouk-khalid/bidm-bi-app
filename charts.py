"""Pure Plotly figure builders for the Superstore Executive BI Dashboard.

These functions take a *filtered* transactions DataFrame and return figures.
They contain no Streamlit code, so they can be reused to render the static
GitHub Pages report (docs/index.html) and the README screenshots.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

ACCENT = "#3B82F6"
SUCCESS = "#10B981"
TEMPLATE = "plotly_dark"


def monthly_aggregate(fdf: pd.DataFrame) -> pd.DataFrame:
    m = (
        fdf.assign(Month=fdf["Order Date"].dt.to_period("M").dt.to_timestamp())
        .groupby("Month", as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        .sort_values("Month")
    )
    m["Margin_Pct"] = (m["Profit"] / m["Sales"] * 100).round(2)
    return m


def fig_trend(fdf: pd.DataFrame) -> go.Figure:
    """Dual-axis executive trend: monthly revenue bars + profit margin % line."""
    m = monthly_aggregate(fdf)
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Bar(x=m["Month"], y=m["Sales"], name="Sales ($)", marker_color=ACCENT),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=m["Month"],
            y=m["Margin_Pct"],
            name="Profit Margin %",
            mode="lines+markers",
            line=dict(color=SUCCESS, width=3),
        ),
        secondary_y=True,
    )
    fig.update_layout(
        title="Monthly Sales vs. Profit Margin %",
        hovermode="x unified",
        template=TEMPLATE,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        margin=dict(t=70),
    )
    fig.update_yaxes(title_text="Sales ($)", secondary_y=False)
    fig.update_yaxes(title_text="Margin %", secondary_y=True)
    return fig


def fig_category(fdf: pd.DataFrame) -> go.Figure:
    """Ranked horizontal bar: sub-category sales, color-encoded by margin %."""
    cat = (
        fdf.groupby("Sub-Category", as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        .sort_values("Sales")
    )
    cat["Margin"] = cat["Profit"] / cat["Sales"] * 100
    fig = px.bar(
        cat,
        x="Sales",
        y="Sub-Category",
        orientation="h",
        color="Margin",
        color_continuous_scale="Tealgrn",
        text_auto=".3s",
        template=TEMPLATE,
        title="Sales by Sub-Category (colored by Profit Margin %)",
        labels={"Margin": "Margin %"},
    )
    fig.update_layout(margin=dict(t=70), coloraxis_colorbar_title="Margin %")
    return fig


def fig_scatter(fdf: pd.DataFrame) -> go.Figure:
    """Relationship: discount rate vs. profit per sub-category (bubble = sales)."""
    g = (
        fdf.groupby(["Category", "Sub-Category"], as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Discount=("Discount", "mean"),
        )
    )
    fig = px.scatter(
        g,
        x="Discount",
        y="Profit",
        size="Sales",
        color="Category",
        hover_name="Sub-Category",
        trendline="ols",
        template=TEMPLATE,
        title="Average Discount vs. Profit by Sub-Category (bubble = Sales)",
        labels={"Discount": "Average Discount Rate", "Profit": "Total Profit ($)"},
    )
    fig.update_layout(margin=dict(t=70))
    return fig


def fig_sunburst(fdf: pd.DataFrame) -> go.Figure:
    """Drill-down: Region → Category → Segment, sized by sales."""
    g = (
        fdf.dropna(subset=["Region", "Category", "Segment"])
        .groupby(["Region", "Category", "Segment"], as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    )
    fig = px.sunburst(
        g,
        path=["Region", "Category", "Segment"],
        values="Sales",
        color="Profit",
        color_continuous_scale="Tealgrn",
        template=TEMPLATE,
        title="Sales Drill-Down: Region → Category → Segment (color = Profit)",
    )
    fig.update_layout(margin=dict(t=70))
    return fig
