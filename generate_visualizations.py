"""
Generates a standalone interactive EDA dashboard (HTML) analyzing the
mutual fund universe: risk/return landscape, category breakdown, cost
analysis, and top-scored funds.
"""
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.io as pio

from data_pipeline import load_and_clean
from scoring import compute_fund_scores

# ---- Theme ----
BG = "#0E1117"
PANEL = "#161922"
TEXT = "#E8E4DC"
MUTED = "#9CA3AF"
CATEGORY_COLORS = {
    "Equity": "#4C9A7A", "Debt": "#5B8FD9", "Hybrid": "#D9A24C",
    "Other": "#9C6FD9", "Solution Oriented": "#D96F6F"
}

df = load_and_clean('data/comprehensive_mutual_funds_data.csv')
df = compute_fund_scores(df)

fig = make_subplots(
    rows=3, cols=2,
    specs=[
        [{"type": "xy", "colspan": 2}, None],
        [{"type": "domain"}, {"type": "xy"}],
        [{"type": "xy", "colspan": 2}, None],
    ],
    subplot_titles=(
        "Risk vs. Return Landscape  (bubble size = fund AUM)",
        "Fund Universe by Category",
        "Expense Ratio Distribution by Category",
        "Top 15 Funds by Composite Score",
    ),
    vertical_spacing=0.11,
    row_heights=[0.42, 0.32, 0.34],
)

# 1. Risk (sd) vs Return (3yr) scatter, colored by category, sized by AUM
for cat, color in CATEGORY_COLORS.items():
    sub = df[df['category'] == cat]
    fig.add_trace(go.Scatter(
        x=sub['sd'], y=sub['returns_3yr'], mode='markers',
        name=cat, legendgroup=cat,
        marker=dict(
            size=sub['fund_size_cr'].clip(upper=20000)**0.35,
            sizemode='area', sizeref=2.*(20000**0.35)/40**2, sizemin=3,
            color=color, opacity=0.7, line=dict(width=0.5, color=BG)
        ),
        text=sub['scheme_name'],
        hovertemplate="<b>%{text}</b><br>Std Dev: %{x:.1f}<br>3yr Return: %{y:.1f}%<extra></extra>"
    ), row=1, col=1)

# 2. Category donut
cat_counts = df['category'].value_counts()
fig.add_trace(go.Pie(
    labels=cat_counts.index, values=cat_counts.values, hole=0.55,
    marker=dict(colors=[CATEGORY_COLORS.get(c, "#888") for c in cat_counts.index]),
    textinfo='label+percent', showlegend=False,
    hovertemplate="<b>%{label}</b><br>%{value} funds<extra></extra>"
), row=2, col=1)

# 3. Expense ratio box plot by category
for cat, color in CATEGORY_COLORS.items():
    sub = df[df['category'] == cat]
    fig.add_trace(go.Box(
        y=sub['expense_ratio'], name=cat, marker_color=color,
        showlegend=False, boxmean=True
    ), row=2, col=2)

# 4. Top 15 funds by score
top15 = df.sort_values('fund_score', ascending=False).head(15).sort_values('fund_score')
fig.add_trace(go.Bar(
    x=top15['fund_score'], y=top15['scheme_name'], orientation='h',
    marker=dict(color=top15['category'].map(CATEGORY_COLORS)),
    text=top15['fund_score'].round(1), textposition='outside',
    showlegend=False,
    hovertemplate="<b>%{y}</b><br>Score: %{x:.1f}<extra></extra>"
), row=3, col=1)

fig.update_xaxes(title_text="Standard Deviation (Volatility)", row=1, col=1,
                  gridcolor="#2A2E38", color=MUTED)
fig.update_yaxes(title_text="3-Year Return (%)", row=1, col=1,
                  gridcolor="#2A2E38", color=MUTED)
fig.update_yaxes(title_text="Expense Ratio (%)", row=2, col=2,
                  gridcolor="#2A2E38", color=MUTED)
fig.update_xaxes(gridcolor="#2A2E38", color=MUTED, row=2, col=2)
fig.update_xaxes(title_text="Composite Score (0-100)", row=3, col=1,
                  gridcolor="#2A2E38", color=MUTED)
fig.update_yaxes(color=MUTED, row=3, col=1, tickfont=dict(size=10))

fig.update_layout(
    template="plotly_dark",
    paper_bgcolor=BG, plot_bgcolor=PANEL,
    font=dict(color=TEXT, family="Helvetica, Arial, sans-serif"),
    title=dict(
        text="Mutual Fund Universe — Exploratory Analysis<br><sup style='color:#9CA3AF'>"
             f"{len(df)} funds · scored on risk-adjusted return, cost, and fund quality</sup>",
        x=0.02, xanchor='left', font=dict(size=22)
    ),
    height=1400, width=1180,
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
                bgcolor="rgba(0,0,0,0)"),
    margin=dict(t=110, l=180, r=40, b=40),
)
for annotation in fig['layout']['annotations']:
    annotation['font'] = dict(size=14, color=TEXT)

pio.write_html(fig, file='eda_dashboard.html', include_plotlyjs='cdn', full_html=True)
print("Saved eda_dashboard.html")
