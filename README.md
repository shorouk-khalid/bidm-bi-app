# Superstore Executive BI Dashboard

BIDM Section 5 - Assignment 3: an interactive, OLAP-style executive BI dashboard built with **Streamlit + Plotly** on a real retail dataset. Slice and dice 9,993 real orders by date, region, category and channel; monitor KPIs with period deltas; drill from region down to sub-category; export the filtered data.

## Dataset

**Superstore retail orders** (the classic Tableau sample dataset): 9,993 order line items, Jan 2015 - Dec 2018, with Order Date, Region, Category / Sub-Category, Customer Segment (channel), Sales, Profit, Quantity and Discount.

- Stored at `data/superstore.csv` and loaded with a relative path via `@st.cache_data`.
- Source: [sample-superstore on GitHub](https://github.com/leonism/sample-superstore/blob/master/data/superstore.csv) (raw CSV, no login required).

## Features

- **4 sidebar OLAP filters**: order-date range, Region (branch), Category, Channel (segment) - with an empty-state guard (`st.warning` + `st.stop()`), so no filter combination can crash the app.
- **5 KPI cards with context**: Total Sales, Net Profit, Profit Margin, Orders and Avg Discount, each with a delta vs. the previous equal-length period or a target.
- **4 interactive Plotly visuals**:
  1. Dual-axis monthly trend (Sales bars + Profit Margin % line)
  2. Ranked sub-category bar, color-encoded by margin %
  3. Discount vs. Profit bubble scatter with OLS trendlines (bubble = Sales)
  4. Region → Category → Segment sunburst drill-down (color = Profit)
- **Automated insight callout**: flags the weakest region-category slice when its margin drops below 5%, or confirms all slices are healthy.
- **Region scorecard** with inline progress bars and monthly sparklines.
- **Filtered CSV download** button.

## Screenshots

| Monthly trend | Sub-category ranking |
| --- | --- |
| ![trend](screenshots/trend.png) | ![category](screenshots/category.png) |

| Discount vs. profit | Drill-down sunburst |
| --- | --- |
| ![scatter](screenshots/scatter.png) | ![sunburst](screenshots/sunburst.png) |

## Business recommendations

1. **Fix Furniture pricing in Central.** Central-Furniture sells $164k at a **-1.8% margin** (a real loss of $2.9k), and Furniture overall earns only 2.5% vs. 17% for Technology and Office Supplies. Re-price or de-list the losing Furniture SKUs in Central and review its supplier costs.
2. **Cap discounts at 20%.** Orders discounted above 20% lose money in aggregate (**-$105k** profit on $346k sales), while orders at 10% or below drive almost all profit. Enforce an approval step for discounts over 20%.
3. **Grow the Home Office channel.** Home Office is the smallest segment ($430k sales) but the most profitable per dollar (14% margin). Targeted B2B marketing to home-office buyers should return more than equivalent Consumer spend.

## Project structure

```
├── app.py                  # main Streamlit BI dashboard
├── charts.py               # pure Plotly figure builders (shared by app + report)
├── build_report.py         # regenerates docs/index.html and screenshots/
├── data/superstore.csv     # real dataset (relative path, < 25 MB)
├── docs/index.html         # standalone interactive Plotly report (GitHub Pages)
├── screenshots/            # rendered charts used in this README
├── requirements.txt
├── .gitignore
└── .streamlit/config.toml  # custom dark executive theme
```

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy

### Option A - Streamlit Community Cloud (full app)

1. Push this folder to a GitHub repository.
2. Sign in at [share.streamlit.io](https://share.streamlit.io) with GitHub.
3. **Create App** → select the repo, branch `main`, file `app.py` → **Deploy**.
4. Every future `git push` updates the live URL automatically.

### Option B - GitHub Pages (static interactive report)

1. `docs/index.html` is already built (or regenerate with `python build_report.py`, which needs `kaleido` for the screenshots).
2. Push to GitHub, then **Settings → Pages → Branch: main, folder: /docs**.
3. The report goes live at `https://<user>.github.io/<repo>/` with full hover/zoom interactivity.
