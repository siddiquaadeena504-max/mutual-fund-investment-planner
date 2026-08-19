# 📈 Mutual Fund Investment Planner

A data-driven mutual fund recommendation engine that profiles an investor's risk
tolerance and generates a diversified, allocated investment plan from a universe
of 800+ real Indian mutual funds — built as an end-to-end data analytics + product
project (data pipeline → scoring model → recommendation logic → interactive dashboard).

**[Live demo]** *(add your deployed Streamlit Cloud link here)*

## Why this project

Most "fund recommender" toy projects just sort a CSV by returns. This one instead:
- Builds a **transparent, explainable scoring model** (not a black box) so every
  recommendation can be justified — important for anything touching financial advice.
- Profiles risk using a **behavioral questionnaire** (loss tolerance, horizon, goal),
  not just age.
- Outputs a **portfolio allocation across categories** (Debt/Hybrid/Equity), not a
  single fund pick — because real investment plans diversify.
- Handles real-world messy data: missing return histories, placeholder `'-'` values
  in risk-ratio columns, category-scale mismatches.

## How it works

```
Raw CSV (814 funds, 20 cols)
        │
        ▼
┌─────────────────────┐
│  data_pipeline.py    │  Clean nulls, coerce types, impute missing
│                       │  ratios by category median
└──────────┬───────────┘
           ▼
┌─────────────────────┐
│  scoring.py           │  Composite 0-100 score per fund:
│                       │  risk-adj. return (35%) + alpha (15%) +
│                       │  blended returns (25%) + cost (10%) + quality (15%)
│                       │  — computed WITHIN category so equity isn't
│                       │  compared against debt on raw return
└──────────┬───────────┘
           ▼
┌─────────────────────┐
│  risk_profile.py      │  Age + horizon + income capacity + loss
│                       │  tolerance + goal → risk bucket (1-5) →
│                       │  target category allocation %
└──────────┬───────────┘
           ▼
┌─────────────────────┐
│  recommender.py       │  Picks top-scored funds per category within
│                       │  the investor's risk band, splits the
│                       │  investment amount accordingly
└──────────┬───────────┘
           ▼
┌─────────────────────┐
│  app.py (Streamlit)   │  Interactive dashboard: risk questionnaire →
│                       │  allocation pie chart → fund cards with
│                       │  rationale → raw fund explorer
└─────────────────────┘
```

## Scoring methodology

Each fund gets a composite score, computed **within its category** (Equity vs Equity,
Debt vs Debt, etc.) so a low-volatility debt fund isn't penalized for not matching
equity returns:

| Component | Weight | Signal |
|---|---|---|
| Sharpe ratio | 20% | Return per unit of total risk |
| Sortino ratio | 15% | Return per unit of downside risk |
| Alpha | 15% | Manager skill vs. benchmark |
| Blended return (1/3/5yr, weighted toward longer horizons) | 25% | Track record |
| Expense ratio | 10% | Cost drag (lower is better) |
| Fund quality (rating, age, log(AUM)) | 15% | Stability & trust signals |

## Risk profiling

A 5-question behavioral survey (age, horizon, % income investable, reaction to a
20% drawdown, and stated goal) maps to one of 5 profiles — Conservative through
Aggressive — each with a target Debt/Hybrid/Equity split. Loss tolerance is weighted
most heavily since behavioral risk tolerance, not just financial capacity, is what
actually determines whether someone stays invested through a downturn.

## Run it locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Project structure

```
mf_project/
├── app.py              # Streamlit dashboard
├── data_pipeline.py    # Load + clean
├── scoring.py           # Fund scoring model
├── risk_profile.py      # Risk questionnaire logic
├── recommender.py       # Allocation + fund selection
├── data/
│   └── comprehensive_mutual_funds_data.csv
├── requirements.txt
└── README.md
```

## Possible extensions

- Backtest recommended portfolios against historical NAV data
- Add an LLM layer to auto-generate a plain-English rationale per recommendation
- SIP goal-based planning (e.g. "I need ₹50L in 10 years" → back-solve required SIP)
- Rebalancing alerts if a fund's rating/score drops significantly after purchase

## Disclaimer

This is an educational/portfolio project. It is **not financial advice**. Fund
scores are derived from historical data (as of the dataset's snapshot date) and
past performance does not guarantee future results.
