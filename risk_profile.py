"""
Risk profiling: converts investor answers into a risk score (1-6, matching
the dataset's risk_level scale) and a target asset allocation.
"""

RISK_PROFILES = {
    1: {
        'label': 'Conservative',
        'description': 'Capital protection is the priority. Low volatility tolerance.',
        'allocation': {'Debt': 70, 'Hybrid': 20, 'Equity': 10},
        'risk_levels': [1, 2],
    },
    2: {
        'label': 'Moderately Conservative',
        'description': 'Mostly stability, open to a bit of growth.',
        'allocation': {'Debt': 55, 'Hybrid': 30, 'Equity': 15},
        'risk_levels': [1, 2, 3],
    },
    3: {
        'label': 'Balanced',
        'description': 'Comfortable with moderate ups and downs for better long-term growth.',
        'allocation': {'Debt': 35, 'Hybrid': 30, 'Equity': 35},
        'risk_levels': [2, 3, 4],
    },
    4: {
        'label': 'Moderately Aggressive',
        'description': 'Growth-focused, can tolerate meaningful short-term swings.',
        'allocation': {'Debt': 20, 'Hybrid': 20, 'Equity': 60},
        'risk_levels': [3, 4, 5],
    },
    5: {
        'label': 'Aggressive',
        'description': 'Maximizing long-term growth, high tolerance for volatility.',
        'allocation': {'Debt': 10, 'Hybrid': 10, 'Equity': 80},
        'risk_levels': [4, 5, 6],
    },
}

def compute_risk_profile(age, horizon_years, monthly_income_pct, loss_tolerance, goal):
    """
    Simple weighted scoring questionnaire -> risk bucket 1-5.
    age: investor age
    horizon_years: investment horizon
    monthly_income_pct: % of income they can invest (proxy for financial cushion)
    loss_tolerance: 1 (sell immediately) to 5 (buy more) - reaction to a 20% portfolio drop
    goal: 'safety' | 'balanced' | 'growth'
    """
    score = 0

    # Age: younger -> more risk capacity
    if age < 30: score += 5
    elif age < 40: score += 4
    elif age < 50: score += 3
    elif age < 60: score += 2
    else: score += 1

    # Horizon: longer -> more risk capacity
    if horizon_years >= 10: score += 5
    elif horizon_years >= 7: score += 4
    elif horizon_years >= 5: score += 3
    elif horizon_years >= 3: score += 2
    else: score += 1

    # Financial cushion
    if monthly_income_pct >= 30: score += 5
    elif monthly_income_pct >= 20: score += 4
    elif monthly_income_pct >= 10: score += 3
    elif monthly_income_pct >= 5: score += 2
    else: score += 1

    # Behavioral loss tolerance (most heavily weighted - it's the real constraint)
    score += loss_tolerance * 2  # 2-10

    # Goal alignment
    goal_map = {'safety': 1, 'balanced': 3, 'growth': 5}
    score += goal_map.get(goal, 3)

    # Total range: 5 + 5 + 5 + 10 + 5 = min 5(low)... let's normalize to 1-5 bucket
    # min possible = 1+1+1+2+1=6, max possible = 5+5+5+10+5=30
    normalized = (score - 6) / (30 - 6)  # 0 to 1
    bucket = min(5, max(1, int(normalized * 5) + 1))

    return bucket, RISK_PROFILES[bucket]

if __name__ == '__main__':
    bucket, profile = compute_risk_profile(age=28, horizon_years=10, monthly_income_pct=25,
                                             loss_tolerance=4, goal='growth')
    print(f"Risk bucket: {bucket} - {profile['label']}")
    print(profile['description'])
    print(profile['allocation'])
