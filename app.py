"""Superstore Executive BI Dashboard.

BIDM Section 5 - Assignment 3: an interactive OLAP-style BI dashboard built
with Streamlit + Plotly on the real Superstore retail dataset (10,000 orders,
Jan 2015 - Dec 2018). Slice by date, region, category and channel (segment); monitor
KPIs with period deltas; drill from region down to sub-category.

Run locally:  streamlit run app.py
"""

from pathlib import Path

import pandas as pd
import streamlit as st

from charts import fig_category, fig_scatter, fig_sunburst, fig_trend

st.set_page_config(
    page_title="Superstore Executive BI Dashboard",
    page_icon=":bar_chart:",
    layout="wide",
)

DATA_PATH = Path(__file__).parent / "data" / "superstore.csv"


@st.cache_data  # runs once; keeps filter clicks fast (OLAP-style caching)
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, parse_dates=["Order Date", "Ship Date"])
    return df


df = load_data()

# ---------------------------------------------------------------- sidebar ---
st.sidebar.title("OLAP Filters")
st.sidebar.caption("Slice & dice the cube: every chart and KPI updates live.")

min_date, max_date = df["Order Date"].min().date(), df["Order Date"].max().date()
date_range = st.sidebar.date_input(
    "Order date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)
regions = st.sidebar.multiselect(
    "Region (branch)", sorted(df["Region"].unique()), default=sorted(df["Region"].unique())
)
categories = st.sidebar.multiselect(
    "Category", sorted(df["Category"].unique()), default=sorted(df["Category"].unique())
)
segments = st.sidebar.multiselect(
    "Channel (segment)", sorted(df["Segment"].unique()), default=sorted(df["Segment"].unique())
)

# ------------------------------------------------------------------- slice ---
start, end = (date_range if len(date_range) == 2 else (min_date, max_date))
mask = (
    df["Order Date"].dt.date.between(start, end)
    & df["Region"].isin(regions)
    & df["Category"].isin(categories)
    & df["Segment"].isin(segments)
)
fdf = df[mask]

# Empty-state guard: never show a traceback on an empty slice.
if fdf.empty:
    st.warning(
        "No transactions match the current filters. "
        "Widen the date range or re-select at least one region, category and channel."
    )
    st.stop()

# ------------------------------------------------------------ period deltas ---
period_days = (pd.Timestamp(end) - pd.Timestamp(start)).days + 1
prev_end = pd.Timestamp(start) - pd.Timedelta(days=1)
prev_start = prev_end - pd.Timedelta(days=period_days - 1)
prev_mask = (
    df["Order Date"].between(prev_start, prev_end)
    & df["Region"].isin(regions)
    & df["Category"].isin(categories)
    & df["Segment"].isin(segments)
)
pdf_ = df[prev_mask]


def pct_delta(current: float, previous: float) -> str | None:
    if previous == 0:
        return None
    return f"{(current - previous) / abs(previous) * 100:+.1f}% vs prev. period"


# ------------------------------------------------------------------- header ---
st.title("Superstore Executive BI Dashboard")
st.caption(
    f"Real retail transactions · {start:%b %d, %Y} – {end:%b %d, %Y} · "
    f"{len(fdf):,} line items across {fdf['Order ID'].nunique():,} orders"
)

# ---------------------------------------------------------------------- KPIs ---
sales, profit = fdf["Sales"].sum(), fdf["Profit"].sum()
margin = profit / sales * 100 if sales else 0.0
orders = fdf["Order ID"].nunique()
avg_discount = fdf["Discount"].mean() * 100

prev_sales, prev_profit = pdf_["Sales"].sum(), pdf_["Profit"].sum()
prev_margin = prev_profit / prev_sales * 100 if prev_sales else 0.0
prev_orders = pdf_["Order ID"].nunique()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Sales", f"${sales:,.0f}", pct_delta(sales, prev_sales))
k2.metric("Net Profit", f"${profit:,.0f}", pct_delta(profit, prev_profit))
k3.metric(
    "Profit Margin",
    f"{margin:.1f}%",
    f"{margin - prev_margin:+.1f} pts vs prev. period" if prev_sales else None,
)
k4.metric("Orders", f"{orders:,}", pct_delta(orders, prev_orders))
k5.metric("Avg Discount", f"{avg_discount:.1f}%", "target ≤ 15%", delta_color="off")

# ------------------------------------------------- automated insight engine ---
combo = (
    fdf.groupby(["Region", "Category"], as_index=False)
    .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
)
combo["Margin"] = combo["Profit"] / combo["Sales"] * 100
worst = combo.nsmallest(1, "Margin").iloc[0]
best_region = fdf.groupby("Region")["Sales"].sum().idxmax()
best_share = fdf.groupby("Region")["Sales"].sum().max() / sales * 100

if worst["Profit"] < 0 or worst["Margin"] < 5:
    st.warning(
        f"Action needed: {worst['Region']} - {worst['Category']} is the weakest slice "
        f"at {worst['Margin']:.1f}% margin (${worst['Profit']:,.0f} profit on "
        f"${worst['Sales']:,.0f} sales). Review discounting and product mix there."
    )
else:
    st.success(
        f"All region-category slices are healthy (lowest margin "
        f"{worst['Margin']:.1f}%). Top performer: {best_region} with "
        f"{best_share:.1f}% of filtered sales."
    )

# ------------------------------------------------------------------- visuals ---
left, right = st.columns(2)
with left:
    st.plotly_chart(fig_trend(fdf), use_container_width=True)
    st.plotly_chart(fig_scatter(fdf), use_container_width=True)
with right:
    st.plotly_chart(fig_category(fdf), use_container_width=True)
    st.plotly_chart(fig_sunburst(fdf), use_container_width=True)

# ------------------------------------------------------- executive scorecard ---
st.subheader("Region Scorecard")
score = (
    fdf.groupby("Region")
    .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), Orders=("Order ID", "nunique"))
    .reset_index()
)
score["Margin %"] = (score["Profit"] / score["Sales"] * 100).round(1)
trend = (
    fdf.assign(Month=fdf["Order Date"].dt.to_period("M").dt.to_timestamp())
    .groupby(["Region", "Month"])["Sales"]
    .sum()
    .reset_index()
)
score["Monthly Trend"] = score["Region"].map(
    trend.groupby("Region")["Sales"].apply(list)
)
st.dataframe(
    score.sort_values("Sales", ascending=False),
    use_container_width=True,
    hide_index=True,
    column_config={
        "Sales": st.column_config.ProgressColumn(
            "Sales ($)", format="$%.0f", min_value=0, max_value=float(score["Sales"].max())
        ),
        "Profit": st.column_config.NumberColumn("Profit ($)", format="$%.0f"),
        "Monthly Trend": st.column_config.LineChartColumn("Monthly Sales Trend"),
    },
)

# ------------------------------------------------------------------ download ---
st.download_button(
    "Download filtered data as CSV",
    fdf.to_csv(index=False).encode("utf-8"),
    file_name="superstore_filtered.csv",
    mime="text/csv",
)
