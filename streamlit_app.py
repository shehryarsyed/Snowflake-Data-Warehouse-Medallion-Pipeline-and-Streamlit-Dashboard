import streamlit as st
import pandas as pd
from snowflake.snowpark.context import get_active_session

st.set_page_config(
    page_title="Glassdoor Employee Reviews Analytics",
    page_icon="📊",
    layout="wide"
)

session = get_active_session()

st.title("Glassdoor Employee Reviews Analytics")
st.markdown(
    "Analysis of **838,566 employee reviews** across "
    "**428 companies** from 2008–2021."
)

st.divider()


# 1. COMPANY PERFORMANCE


st.header("1. Company Performance")
st.markdown(
    "Top 10 companies by review volume and their average overall ratings."
)

#top 10 companies by review volume
#ranking by their average overall ratings

company_df = session.sql("""
    SELECT
        FIRM,
        TOTAL_REVIEWS,
        AVG_OVERALL_RATING
    FROM DB_PROJECT_GROUP_26.GOLD.COMPANY_PERFORMANCE
    ORDER BY TOTAL_REVIEWS DESC
    LIMIT 10
""").to_pandas()

col1, col2 = st.columns(2)

with col1:
    st.subheader("Top 10 Companies by Review Volume")
    st.bar_chart(
        company_df.set_index("FIRM")[["TOTAL_REVIEWS"]]
    )

with col2:
    st.subheader("Average Overall Rating")
    st.bar_chart(
        company_df.set_index("FIRM")[["AVG_OVERALL_RATING"]]
    )

st.dataframe(company_df, use_container_width=True)

st.divider()


# 2. EMPLOYEE SATISFACTION DRIVERS


st.header("2. Employee Satisfaction Drivers")
st.markdown(
    "Comparison of average employee satisfaction ratings "
    "across six workplace dimensions. Includes companies "
    "with at least 50 reviews (385 companies)."
)

#average ratings of satisfaction factors

drivers_df = session.sql("""
    SELECT 'Work-Life Balance' AS FACTOR,
           ROUND(AVG(AVG_WORK_LIFE_BALANCE), 2) AS AVG_RATING
    FROM DB_PROJECT_GROUP_26.GOLD.SATISFACTION_DRIVERS

    UNION ALL

    SELECT 'Culture & Values',
           ROUND(AVG(AVG_CULTURE_VALUES), 2)
    FROM DB_PROJECT_GROUP_26.GOLD.SATISFACTION_DRIVERS

    UNION ALL

    SELECT 'Diversity & Inclusion',
           ROUND(AVG(AVG_DIVERSITY_INCLUSION), 2)
    FROM DB_PROJECT_GROUP_26.GOLD.SATISFACTION_DRIVERS

    UNION ALL

    SELECT 'Career Opportunities',
           ROUND(AVG(AVG_CAREER_OPPORTUNITIES), 2)
    FROM DB_PROJECT_GROUP_26.GOLD.SATISFACTION_DRIVERS

    UNION ALL

    SELECT 'Compensation & Benefits',
           ROUND(AVG(AVG_COMP_BENEFITS), 2)
    FROM DB_PROJECT_GROUP_26.GOLD.SATISFACTION_DRIVERS

    UNION ALL

    SELECT 'Senior Management',
           ROUND(AVG(AVG_SENIOR_MANAGEMENT), 2)
    FROM DB_PROJECT_GROUP_26.GOLD.SATISFACTION_DRIVERS

    ORDER BY AVG_RATING DESC
""").to_pandas()

st.subheader("Average Ratings by Satisfaction Factor")
st.bar_chart(
    drivers_df.set_index("FACTOR")[["AVG_RATING"]]
)

st.dataframe(drivers_df, use_container_width=True)

st.caption(
    "Ratings are averaged across company-level averages, "
    "giving each qualifying company equal weight."
)

st.divider()


# 3. EMPLOYEE SENTIMENT TRENDS


st.header("3. Employee Sentiment Trends")
st.markdown(
    "Monthly changes in average employee overall ratings "
    "from January 2008 through June 2021."
)

#monthly avg ratings

trends_df = session.sql("""
    SELECT
        DATE_FROM_PARTS(REVIEW_YEAR, REVIEW_MONTH, 1) AS REVIEW_DATE,
        TOTAL_REVIEWS,
        AVG_OVERALL_RATING
    FROM DB_PROJECT_GROUP_26.GOLD.EMPLOYEE_SENTIMENT_TRENDS
    ORDER BY REVIEW_YEAR, REVIEW_MONTH
""").to_pandas()

st.subheader("Monthly Average Overall Rating")

trends_df["REVIEW_DATE"] = pd.to_datetime(trends_df["REVIEW_DATE"])

st.line_chart(
    trends_df.set_index("REVIEW_DATE")[["AVG_OVERALL_RATING"]]
)

st.subheader("Monthly Review Volume")
st.bar_chart(
    trends_df.set_index("REVIEW_DATE")[["TOTAL_REVIEWS"]]
)

st.divider()


# Dataset summary

st.header("Project Dataset Summary")

col1, col2, col3 = st.columns(3)

col1.metric("Total Employee Reviews", "838,566")
col2.metric("Companies Analyzed", "428")
col3.metric("Review Period", "2008–2021")

st.caption(
    "Source: Glassdoor employee reviews dataset. "
    "Data processed using Snowflake Bronze, Silver, and Gold layers."
)

