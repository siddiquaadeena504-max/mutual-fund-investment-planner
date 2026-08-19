"""
Data pipeline: load, clean, and engineer features for the mutual fund recommender.
"""
import pandas as pd
import numpy as np

def load_and_clean(path):
    df = pd.read_csv(path)

    # Convert '-' placeholders to NaN, then to float for ratio columns
    ratio_cols = ['sortino', 'alpha', 'sd', 'beta', 'sharpe']
    for c in ratio_cols:
        df[c] = pd.to_numeric(df[c].replace('-', np.nan), errors='coerce')

    # Drop funds missing 1yr returns (core signal) or scheme_name
    df = df.dropna(subset=['scheme_name', 'returns_1yr'])

    # Fill missing 3yr/5yr returns with 1yr as a conservative proxy (flag it)
    df['returns_3yr_estimated'] = df['returns_3yr'].isna()
    df['returns_5yr_estimated'] = df['returns_5yr'].isna()
    df['returns_3yr'] = df['returns_3yr'].fillna(df['returns_1yr'])
    df['returns_5yr'] = df['returns_5yr'].fillna(df['returns_3yr'])

    # Fill missing ratio columns with category median (safer than 0)
    for c in ratio_cols:
        df[c] = df.groupby('category')[c].transform(lambda x: x.fillna(x.median()))
        df[c] = df[c].fillna(df[c].median())  # global fallback

    # Basic sanity filters: remove funds with implausible expense ratios or tiny AUM (likely data errors / illiquid)
    df = df[(df['expense_ratio'] > 0) & (df['expense_ratio'] < 5)]
    df = df[df['fund_size_cr'] > 0]

    df = df.reset_index(drop=True)
    return df

if __name__ == '__main__':
    df = load_and_clean('/mnt/user-data/uploads/comprehensive_mutual_funds_data.csv')
    print(f"Cleaned dataset: {df.shape[0]} funds, {df.shape[1]} columns")
    print(df[['scheme_name','category','risk_level','returns_1yr','sharpe','expense_ratio']].head())
