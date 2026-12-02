"""Build docs/index.html (GitHub Pages fallback report) and README screenshots.

Reads the real dataset, rebuilds every dashboard figure through charts.py
(the same functions the live app uses), then:
  - writes a standalone interactive Plotly report to docs/index.html
  - renders each figure to screenshots/*.png for the README

Usage:  python build_report.py
"""

from pathlib import Path

import pandas as pd
import plotly.io as pio

from charts import fig_category, fig_scatter, fig_sunburst, fig_trend

ROOT = Path(__file__).parent
df = pd.read_csv(ROOT / "data" / "superstore.csv", parse_dates=["Order Date", "Ship Date"])

figs = {
    "trend": fig_trend(df),
    "category": fig_category(df),
    "scatter": fig_scatter(df),
    "sunburst": fig_sunburst(df),
}

blocks = [
    "<h1>Superstore Executive BI Report</h1>",
    "<p>Interactive Plotly report generated from the same figures as the live "
    "Streamlit dashboard (BIDM Section 5, Assignment 3). Hover, zoom and click "
    "legends to explore.</p>",
]
for name, fig in figs.items():
    blocks.append(pio.to_html(fig, full_html=False, include_plotlyjs="cdn" if name == "trend" else False))
    fig.write_image(ROOT / "screenshots" / f"{name}.png", width=1100, height=650, scale=2)

html = (
    "<!doctype html><html><head><meta charset='utf-8'>"
    "<meta name='viewport' content='width=device-width, initial-scale=1'>"
    "<title>Superstore Executive BI Report</title>"
    "<style>body{background:#0E1117;color:#E6EDF3;font-family:sans-serif;"
    "max-width:1150px;margin:0 auto;padding:24px}</style></head><body>"
    + "".join(blocks)
    + "</body></html>"
)
(ROOT / "docs").mkdir(exist_ok=True)
(ROOT / "docs" / "index.html").write_text(html, encoding="utf-8")
print("docs/index.html written,", len(html), "bytes")
