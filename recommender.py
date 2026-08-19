"""
Recommendation engine: given a risk profile, allocate investment across
categories and pick top-scored specific funds within each.
"""
import pandas as pd

def recommend_portfolio(df, risk_bucket, profile, investment_amount,
                         investment_type='sip', funds_per_category=2, prefer_rating=3):
    """
    df: scored dataframe (must have 'fund_score', 'category', 'risk_level')
    Returns a dict: {category: [fund recommendations with allocated amount]}
    """
    allocation = profile['allocation']
    allowed_risk = profile['risk_levels']
    amount_col = 'min_sip' if investment_type == 'sip' else 'min_lumpsum'

    results = {}
    for category, pct in allocation.items():
        if pct == 0:
            continue
        pool = df[
            (df['category'] == category) &
            (df['risk_level'].isin(allowed_risk)) &
            (df['rating'] >= prefer_rating)
        ].sort_values('fund_score', ascending=False)

        # relax rating filter if not enough funds
        if len(pool) < funds_per_category:
            pool = df[
                (df['category'] == category) &
                (df['risk_level'].isin(allowed_risk))
            ].sort_values('fund_score', ascending=False)

        picks = pool.head(funds_per_category)
        if picks.empty:
            continue

        category_amount = investment_amount * (pct / 100)
        per_fund_amount = category_amount / len(picks)

        fund_list = []
        for _, row in picks.iterrows():
            fund_list.append({
                'scheme_name': row['scheme_name'],
                'amc_name': row['amc_name'],
                'sub_category': row['sub_category'],
                'fund_score': round(row['fund_score'], 1),
                'rating': int(row['rating']),
                'returns_1yr': row['returns_1yr'],
                'returns_3yr': row['returns_3yr'],
                'expense_ratio': row['expense_ratio'],
                'min_investment': row[amount_col],
                'allocated_amount': round(per_fund_amount, 2),
                'allocation_pct': round(pct / len(picks), 1),
            })
        results[category] = {'target_pct': pct, 'target_amount': round(category_amount, 2), 'funds': fund_list}

    return results

def format_report(results, risk_bucket, profile, investment_amount, investment_type):
    lines = []
    lines.append(f"Risk Profile: {profile['label']} (bucket {risk_bucket}/5)")
    lines.append(f"{profile['description']}")
    lines.append(f"Investment: {'₹' + str(investment_amount) + '/month (SIP)' if investment_type=='sip' else '₹' + str(investment_amount) + ' lumpsum'}")
    lines.append("")
    for cat, data in results.items():
        lines.append(f"{cat}: {data['target_pct']}% (₹{data['target_amount']:.0f})")
        for f in data['funds']:
            lines.append(f"  - {f['scheme_name']} ({f['amc_name']}) | Score: {f['fund_score']} | "
                          f"3yr Return: {f['returns_3yr']}% | Expense: {f['expense_ratio']}% | "
                          f"Allocated: ₹{f['allocated_amount']:.0f}")
        lines.append("")
    return "\n".join(lines)

if __name__ == '__main__':
    from data_pipeline import load_and_clean
    from scoring import compute_fund_scores
    from risk_profile import compute_risk_profile

    df = load_and_clean('/mnt/user-data/uploads/comprehensive_mutual_funds_data.csv')
    df = compute_fund_scores(df)

    bucket, profile = compute_risk_profile(age=28, horizon_years=10, monthly_income_pct=25,
                                             loss_tolerance=4, goal='growth')
    results = recommend_portfolio(df, bucket, profile, investment_amount=10000, investment_type='sip')
    print(format_report(results, bucket, profile, 10000, 'sip'))
