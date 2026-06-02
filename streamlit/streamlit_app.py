"""
Credit Union Member Intelligence Dashboard
Powered by Snowflake ML - Churn Prediction & Next Best Product

Deploy as Streamlit-in-Snowflake:
  CREATE STREAMLIT ML_DEMO.CREDIT_UNION.MEMBER_INTELLIGENCE_DASHBOARD
    ROOT_LOCATION = '@ML_DEMO.CREDIT_UNION.STREAMLIT_STAGE'
    MAIN_FILE = 'streamlit_app.py'
    QUERY_WAREHOUSE = 'DEMO_WH';
"""

import streamlit as st
from snowflake.snowpark.context import get_active_session

# --- Page Config ---
st.set_page_config(
    page_title="Member Intelligence",
    page_icon="🏦",
    layout="wide"
)

# --- Session ---
session = get_active_session()

# --- Product Mapping (model returns encoded class numbers) ---
PRODUCT_MAP = {
    '0': 'Auto Loan',
    '1': 'CD (Certificate of Deposit)',
    '2': 'Credit Card',
    '3': 'Home Equity Line',
    '4': 'Investment Account',
    '5': 'Mortgage',
    '6': 'Personal Loan'
}

PRODUCT_REASONS = {
    'Auto Loan': 'Member is in a prime age/income bracket for vehicle financing and does not currently hold an auto loan.',
    'CD (Certificate of Deposit)': 'Member has significant savings balance and tenure suggesting readiness for higher-yield fixed-term products.',
    'Credit Card': 'Member has limited product diversification - a credit card builds engagement and transaction activity.',
    'Home Equity Line': 'Member has strong credit score and likely homeownership indicators without an existing HELOC.',
    'Investment Account': 'Member has high balance and income suggesting capacity for wealth-building products.',
    'Mortgage': 'Member profile suggests home-buying readiness: age, income, and credit score align with mortgage qualification.',
    'Personal Loan': 'Member could benefit from debt consolidation or financing flexibility based on their activity patterns.'
}

# --- Sidebar ---
st.sidebar.title("Member Intelligence")
st.sidebar.markdown("---")
page = st.sidebar.radio(
    "Navigate",
    ["Overview Dashboard", "Member Lookup", "Action Lists"]
)
st.sidebar.markdown("---")
st.sidebar.caption("Powered by Snowflake ML")
st.sidebar.caption("Models: Churn Predictor v1 | Next Best Product v1")


# === OVERVIEW DASHBOARD ===
if page == "Overview Dashboard":
    st.title("Member Intelligence Overview")
    st.markdown("Real-time member scoring powered by ML models registered in Snowflake.")

    # KPI metrics
    kpi_data = session.sql("""
        SELECT 
            COUNT(*) AS TOTAL_MEMBERS,
            SUM(CASE WHEN CHURN_PREDICTION:output_feature_0::INT = 1 THEN 1 ELSE 0 END) AS AT_RISK,
            ROUND(AVG(CASE WHEN CHURN_PREDICTION:output_feature_0::INT = 1 THEN 1.0 ELSE 0.0 END) * 100, 1) AS CHURN_RATE,
            ROUND(AVG(TOTAL_BALANCE), 0) AS AVG_BALANCE
        FROM ML_DEMO.CREDIT_UNION.MEMBER_SCORES
    """).to_pandas()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Members", f"{kpi_data['TOTAL_MEMBERS'].iloc[0]:,}")
    col2.metric("At-Risk Members", f"{kpi_data['AT_RISK'].iloc[0]:,}", delta=None)
    col3.metric("Churn Risk Rate", f"{kpi_data['CHURN_RATE'].iloc[0]}%")
    col4.metric("Avg Balance", f"${kpi_data['AVG_BALANCE'].iloc[0]:,.0f}")

    st.markdown("---")

    # Two-column layout
    left_col, right_col = st.columns(2)

    with left_col:
        st.subheader("Churn Risk by Region")
        region_data = session.sql("""
            SELECT 
                REGION,
                COUNT(*) AS TOTAL,
                SUM(CASE WHEN CHURN_PREDICTION:output_feature_0::INT = 1 THEN 1 ELSE 0 END) AS AT_RISK,
                ROUND(AVG(CASE WHEN CHURN_PREDICTION:output_feature_0::INT = 1 THEN 1.0 ELSE 0.0 END) * 100, 1) AS CHURN_RATE_PCT
            FROM ML_DEMO.CREDIT_UNION.MEMBER_SCORES
            GROUP BY REGION
            ORDER BY CHURN_RATE_PCT DESC
        """).to_pandas()
        st.bar_chart(region_data.set_index("REGION")["CHURN_RATE_PCT"])
        st.dataframe(region_data, use_container_width=True)

    with right_col:
        st.subheader("Next Best Product Recommendations")
        nbp_data = session.sql("""
            SELECT 
                NBP_PREDICTION:output_feature_0::STRING AS RECOMMENDED_PRODUCT,
                COUNT(*) AS MEMBER_COUNT
            FROM ML_DEMO.CREDIT_UNION.MEMBER_SCORES
            GROUP BY 1
            ORDER BY MEMBER_COUNT DESC
        """).to_pandas()
        nbp_data['RECOMMENDED_PRODUCT'] = nbp_data['RECOMMENDED_PRODUCT'].map(lambda x: PRODUCT_MAP.get(str(x), x))
        st.bar_chart(nbp_data.set_index("RECOMMENDED_PRODUCT")["MEMBER_COUNT"])
        st.dataframe(nbp_data, use_container_width=True)

    st.markdown("---")
    st.subheader("Churn Risk by Employment Status")
    emp_data = session.sql("""
        SELECT 
            EMPLOYMENT_STATUS,
            COUNT(*) AS TOTAL,
            SUM(CASE WHEN CHURN_PREDICTION:output_feature_0::INT = 1 THEN 1 ELSE 0 END) AS AT_RISK,
            ROUND(AVG(CASE WHEN CHURN_PREDICTION:output_feature_0::INT = 1 THEN 1.0 ELSE 0.0 END) * 100, 1) AS CHURN_RATE_PCT
        FROM ML_DEMO.CREDIT_UNION.MEMBER_SCORES
        GROUP BY EMPLOYMENT_STATUS
        ORDER BY CHURN_RATE_PCT DESC
    """).to_pandas()
    st.dataframe(emp_data, use_container_width=True)


# === MEMBER LOOKUP ===
elif page == "Member Lookup":
    st.title("Member Lookup")
    st.markdown("Search for a specific member to view their risk profile and product recommendation.")

    member_id = st.number_input("Enter Member ID", min_value=1, max_value=10000, value=1, step=1)

    if st.button("Look Up Member", type="primary"):
        member_data = session.sql(f"""
            SELECT 
                MEMBER_ID, AGE, ANNUAL_INCOME, CREDIT_SCORE, TENURE_MONTHS,
                EMPLOYMENT_STATUS, REGION, MARITAL_STATUS,
                TOTAL_BALANCE, NUM_PRODUCTS, NUM_DEPOSITS, DAYS_SINCE_LAST_DEPOSIT,
                CHURN_PREDICTION:output_feature_0::INT AS CHURN_RISK,
                NBP_PREDICTION:output_feature_0::STRING AS RECOMMENDED_PRODUCT
            FROM ML_DEMO.CREDIT_UNION.MEMBER_SCORES
            WHERE MEMBER_ID = {member_id}
        """).to_pandas()

        if len(member_data) == 0:
            st.warning("Member not found.")
        else:
            row = member_data.iloc[0]

            # Risk indicator
            churn_risk = int(row['CHURN_RISK'])
            if churn_risk == 1:
                st.error(f"HIGH CHURN RISK - This member is likely to leave the credit union")
            else:
                st.success(f"LOW CHURN RISK - This member appears stable")

            # Member profile
            st.subheader("Member Profile")
            col1, col2, col3 = st.columns(3)

            with col1:
                st.markdown("**Demographics**")
                st.write(f"Age: {row['AGE']}")
                st.write(f"Income: ${row['ANNUAL_INCOME']:,.0f}")
                st.write(f"Credit Score: {row['CREDIT_SCORE']}")
                st.write(f"Marital Status: {row['MARITAL_STATUS']}")

            with col2:
                st.markdown("**Membership**")
                st.write(f"Tenure: {row['TENURE_MONTHS']} months")
                st.write(f"Region: {row['REGION']}")
                st.write(f"Employment: {row['EMPLOYMENT_STATUS']}")
                st.write(f"Products Held: {row['NUM_PRODUCTS']}")

            with col3:
                st.markdown("**Financial Activity**")
                st.write(f"Total Balance: ${row['TOTAL_BALANCE']:,.2f}")
                st.write(f"Direct Deposits: {row['NUM_DEPOSITS']}")
                st.write(f"Days Since Last Deposit: {row['DAYS_SINCE_LAST_DEPOSIT']}")

            st.markdown("---")
            st.subheader("Recommendation")
            product_code = str(row['RECOMMENDED_PRODUCT'])
            product_name = PRODUCT_MAP.get(product_code, product_code)
            product_reason = PRODUCT_REASONS.get(product_name, '')
            st.info(f"**Next Best Product:** {product_name}")
            if product_reason:
                st.markdown(f"**Why:** {product_reason}")

            # Product holdings
            holdings = session.sql(f"""
                SELECT PRODUCT_TYPE, STATUS, ENROLLED_DATE
                FROM ML_DEMO.CREDIT_UNION.PRODUCT_HOLDINGS
                WHERE MEMBER_ID = {member_id}
                ORDER BY ENROLLED_DATE DESC
            """).to_pandas()

            if len(holdings) > 0:
                st.subheader("Current Product Holdings")
                st.dataframe(holdings, use_container_width=True)


# === ACTION LISTS ===
elif page == "Action Lists":
    st.title("Action Lists")
    st.markdown("Prioritized member lists for outreach and retention campaigns.")

    tab1, tab2 = st.tabs(["Retention Priority", "Cross-Sell Opportunities"])

    with tab1:
        st.subheader("Top 50 Members At Risk of Churning")
        st.markdown("These members are predicted to leave - prioritize retention outreach.")

        at_risk = session.sql("""
            SELECT 
                MEMBER_ID,
                AGE,
                ANNUAL_INCOME,
                CREDIT_SCORE,
                TENURE_MONTHS,
                EMPLOYMENT_STATUS,
                REGION,
                TOTAL_BALANCE,
                NUM_PRODUCTS,
                DAYS_SINCE_LAST_DEPOSIT
            FROM ML_DEMO.CREDIT_UNION.MEMBER_SCORES
            WHERE CHURN_PREDICTION:output_feature_0::INT = 1
            ORDER BY TOTAL_BALANCE DESC
            LIMIT 50
        """).to_pandas()

        st.dataframe(at_risk, use_container_width=True)
        st.caption(f"Showing {len(at_risk)} high-value at-risk members (sorted by balance)")

    with tab2:
        st.subheader("Cross-Sell Opportunities by Product")
        st.markdown("Members most likely to adopt each product type.")

        product_filter = st.selectbox(
            "Filter by Recommended Product",
            ["ALL", "AUTO_LOAN", "MORTGAGE", "CREDIT_CARD", "HOME_EQUITY",
             "PERSONAL_LOAN", "CD", "INVESTMENT"]
        )

        query = """
            SELECT 
                MEMBER_ID,
                AGE,
                ANNUAL_INCOME,
                CREDIT_SCORE,
                TENURE_MONTHS,
                REGION,
                NUM_PRODUCTS,
                NBP_PREDICTION:output_feature_0::STRING AS RECOMMENDED_PRODUCT
            FROM ML_DEMO.CREDIT_UNION.MEMBER_SCORES
            WHERE CHURN_PREDICTION:output_feature_0::INT = 0
        """
        if product_filter != "ALL":
            query += f" AND NBP_PREDICTION:output_feature_0::STRING = '{product_filter}'"
        query += " ORDER BY ANNUAL_INCOME DESC LIMIT 100"

        cross_sell = session.sql(query).to_pandas()
        cross_sell['RECOMMENDED_PRODUCT'] = cross_sell['RECOMMENDED_PRODUCT'].map(lambda x: PRODUCT_MAP.get(str(x), x))
        st.dataframe(cross_sell, use_container_width=True)
        st.caption(f"Showing {len(cross_sell)} cross-sell candidates (non-churning members)")
