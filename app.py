"""
Mutual Fund Investment Plan Recommender — Streamlit dashboard.
Run: streamlit run app.py
"""
import streamlit as st
import pandas as pd
import plotly.express as px

from data_pipeline import load_and_clean
from scoring import compute_fund_scores
from risk_profile import compute_risk_profile, RISK_PROFILES
from recommender import recommend_portfolio

st.set_page_config(page_title="Mutual Fund Investment Planner", page_icon="📈", layout="wide")

# ---------- Styling ----------
st.markdown("""
<style>
    .stApp { background-color: #0E1117; }
    h1, h2, h3 { color: #E8E4DC; }
    .metric-card {
        background: #1A1D24; border: 1px solid #2A2E38; border-radius: 10px;
        padding: 16px; margin-bottom: 8px;
    }
    .fund-card {
        background: #161922; border-left: 3px solid #4C9A7A; border-radius: 6px;
        padding: 14px 18px; margin-bottom: 10px;
    }
    .fund-name { font-size: 1.05rem; font-weight: 600; color: #F0EDE6; }
    .fund-meta { color: #9CA3AF; font-size: 0.85rem; }
</style>
""", unsafe_allow_html=True)

# ---------- Data loading (cached) ----------
@st.cache_data
def get_scored_data():
    df = load_and_clean('data/comprehensive_mutual_funds_data.csv')
    df = compute_fund_scores(df)
    return df

df = get_scored_data()

st.title("📈 Mutual Fund Investment Planner")
st.caption(f"Data-driven fund recommendations from a universe of {len(df)} mutual funds")

# ---------- Sidebar: investor inputs ----------
with st.sidebar:
    st.header("Your Investment Profile")
    age = st.slider("Age", 18, 70, 28)
    horizon = st.slider("Investment horizon (years)", 1, 25, 10)
    income_pct = st.slider("% of monthly income you can invest", 1, 50, 20)
    loss_tolerance = st.select_slider(
        "If your portfolio dropped 20% in a month, you'd...",
        options=[1, 2, 3, 4, 5],
        value=3,
        format_func=lambda x: {
            1: "Sell everything", 2: "Sell some", 3: "Hold and wait",
            4: "Stay invested calmly", 5: "Invest more"
        }[x]
    )
    goal = st.radio("Primary goal", ["safety", "balanced", "growth"], index=1,
                     format_func=lambda x: x.capitalize())

    st.divider()
    investment_type = st.radio("Investment mode", ["sip", "lumpsum"],
                                format_func=lambda x: "Monthly SIP" if x == "sip" else "One-time Lumpsum")
    amount = st.number_input(
        f"{'Monthly SIP' if investment_type=='sip' else 'Lumpsum'} amount (₹)",
        min_value=500, value=10000, step=500
    )
    funds_per_cat = st.slider("Funds per category", 1, 4, 2)
    generate = st.button("Generate My Plan", type="primary", use_container_width=True)

# ---------- Main panel ----------
if generate or 'results' in st.session_state:
    if generate:
        bucket, profile = compute_risk_profile(age, horizon, income_pct, loss_tolerance, goal)
        results = recommend_portfolio(df, bucket, profile, amount, investment_type, funds_per_cat)
        st.session_state['results'] = results
        st.session_state['profile'] = profile
        st.session_state['bucket'] = bucket
        st.session_state['amount'] = amount
        st.session_state['investment_type'] = investment_type

    results = st.session_state['results']
    profile = st.session_state['profile']
    bucket = st.session_state['bucket']
    amount = st.session_state['amount']
    investment_type = st.session_state['investment_type']

    col1, col2, col3 = st.columns(3)
    col1.metric("Risk Profile", profile['label'])
    col2.metric("Investment", f"₹{amount:,.0f}" + (" /mo" if investment_type == 'sip' else ""))
    col3.metric("Categories", len(results))
    st.info(profile['description'])

    st.subheader("Recommended Allocation")
    alloc_data = pd.DataFrame([
        {'Category': cat, 'Allocation %': data['target_pct'], 'Amount': data['target_amount']}
        for cat, data in results.items()
    ])
    c1, c2 = st.columns([1, 1.4])
    with c1:
        fig = px.pie(alloc_data, names='Category', values='Allocation %', hole=0.5,
                      color_discrete_sequence=px.colors.qualitative.Set2)
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                            font_color='#E8E4DC', showlegend=True, height=350,
                            margin=dict(t=10, b=10, l=10, r=10))
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        st.dataframe(alloc_data.set_index('Category'), use_container_width=True)

    st.subheader("Recommended Funds")
    for cat, data in results.items():
        st.markdown(f"#### {cat} — {data['target_pct']}% (₹{data['target_amount']:,.0f})")
        for f in data['funds']:
            est_note = ""
            st.markdown(f"""
            <div class="fund-card">
                <div class="fund-name">{f['scheme_name']}</div>
                <div class="fund-meta">{f['amc_name']} · {f['sub_category']} · Rating: {'⭐'*f['rating']}</div>
                <div class="fund-meta">Score: {f['fund_score']}/100 &nbsp;|&nbsp; 1yr: {f['returns_1yr']}% &nbsp;|&nbsp;
                3yr: {f['returns_3yr']}% &nbsp;|&nbsp; Expense: {f['expense_ratio']}%
                &nbsp;|&nbsp; Suggested: ₹{f['allocated_amount']:,.0f}</div>
            </div>
            """, unsafe_allow_html=True)

    st.caption("⚠️ This is an educational/portfolio project, not financial advice. Fund scores are derived "
               "from historical data and do not guarantee future performance.")

else:
    st.markdown("### 👈 Fill in your profile and click **Generate My Plan**")
    st.markdown("This tool profiles your risk tolerance and recommends a diversified mutual fund "
                "portfolio from a dataset of 800+ real Indian mutual funds, scored on risk-adjusted "
                "returns, cost, and fund quality.")

    st.subheader("Explore the fund universe")
    fc1, fc2 = st.columns(2)
    with fc1:
        cat_filter = st.selectbox("Category", ["All"] + sorted(df['category'].unique().tolist()))
    with fc2:
        min_rating = st.slider("Minimum rating", 0, 5, 0)

    filtered = df.copy()
    if cat_filter != "All":
        filtered = filtered[filtered['category'] == cat_filter]
    filtered = filtered[filtered['rating'] >= min_rating]

    st.dataframe(
        filtered.sort_values('fund_score', ascending=False)[
            ['scheme_name', 'category', 'sub_category', 'risk_level', 'rating',
             'returns_1yr', 'returns_3yr', 'expense_ratio', 'fund_score']
        ].head(50),
        use_container_width=True, height=400
    )
