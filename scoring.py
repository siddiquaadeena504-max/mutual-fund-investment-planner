"""
Fund scoring logic: composite score combining risk-adjusted return,
consistency, cost, and fund quality — within a risk-matched universe.
"""
import pandas as pd
import numpy as np

def normalize(series, higher_is_better=True):
    """Min-max normalize to 0-1."""
    s = series.astype(float)
    if s.max() == s.min():
        return pd.Series(0.5, index=s.index)
    norm = (s - s.min()) / (s.max() - s.min())
    return norm if higher_is_better else 1 - norm

def compute_fund_scores(df):
    """
    Composite score (0-100) per fund, computed within each category
    so equity funds aren't unfairly compared to debt funds on raw returns.
    Weights:
      - Risk-adjusted return (sharpe, sortino): 35%
      - Alpha (skill vs benchmark): 15%
      - Historical returns (1/3/5yr blended): 25%
      - Cost (expense ratio, lower better): 10%
      - Fund quality (rating, age, size): 15%
    """
    df = df.copy()

    def score_group(g):
        sharpe_n = normalize(g['sharpe'])
        sortino_n = normalize(g['sortino'])
        alpha_n = normalize(g['alpha'])
        cost_n = normalize(g['expense_ratio'], higher_is_better=False)

        blended_return = (0.2 * g['returns_1yr'] + 0.35 * g['returns_3yr'] + 0.45 * g['returns_5yr'])
        return_n = normalize(blended_return)

        rating_n = normalize(g['rating'])
        age_n = normalize(g['fund_age_yr'].clip(upper=15))  # cap benefit after 15yrs
        size_n = normalize(np.log1p(g['fund_size_cr']))     # log scale, huge funds don't dominate

        quality_n = 0.5 * rating_n + 0.25 * age_n + 0.25 * size_n

        composite = (
            0.20 * sharpe_n +
            0.15 * sortino_n +
            0.15 * alpha_n +
            0.25 * return_n +
            0.10 * cost_n +
            0.15 * quality_n
        )
        return composite * 100

    df['fund_score'] = df.groupby('category', group_keys=False).apply(
        lambda g: score_group(g)
    )
    return df

if __name__ == '__main__':
    from data_pipeline import load_and_clean
    df = load_and_clean('/mnt/user-data/uploads/comprehensive_mutual_funds_data.csv')
    df = compute_fund_scores(df)
    top = df.sort_values('fund_score', ascending=False)[
        ['scheme_name','category','risk_level','fund_score','returns_3yr','sharpe','expense_ratio']
    ].head(10)
    print(top.to_string(index=False))
