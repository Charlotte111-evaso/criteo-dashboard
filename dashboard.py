import streamlit as st
import pandas as pd
import plotly.express as px

# Load data
campaigns = pd.read_csv("campaigns.csv", parse_dates=["launch_date", "end_date"])
performance = pd.read_csv("performance.csv", parse_dates=["date"])
customers = pd.read_csv("customers.csv")
summary = pd.read_csv("campaign_kpi_summary.csv")

# Merge performance with campaign metadata
performance_merged = performance.merge(campaigns, on="campaign_id")

# Streamlit layout
st.set_page_config(page_title="Criteo Campaign Dashboard", layout="wide")
st.title("📊 Criteo Campaign Performance Dashboard")

# Sidebar filters
with st.sidebar:
    st.header("Filter Campaign Data")
    selected_region = st.multiselect("Region", campaigns["region"].unique(), default=campaigns["region"].unique())
    selected_campaigns = st.multiselect("Campaign", campaigns["campaign_id"].unique(), default=campaigns["campaign_id"].unique())
    selected_dates = st.date_input("Date Range", [performance["date"].min(), performance["date"].max()])

# Filter data
filtered_data = performance_merged[
    (performance_merged["region"].isin(selected_region)) &
    (performance_merged["campaign_id"].isin(selected_campaigns)) &
    (performance_merged["date"] >= pd.to_datetime(selected_dates[0])) &
    (performance_merged["date"] <= pd.to_datetime(selected_dates[1]))
]

# KPI Cards
total_revenue = filtered_data["revenue"].sum()
total_clicks = filtered_data["clicks"].sum()
total_impressions = filtered_data["impressions"].sum()
total_conversions = filtered_data["conversions"].sum()
ctr = total_clicks / total_impressions if total_impressions > 0 else 0
conversion_rate = total_conversions / total_clicks if total_clicks > 0 else 0

st.markdown("### 📌 Key Metrics")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Revenue", f"${total_revenue:,.2f}")
col2.metric("Click-Through Rate", f"{ctr:.2%}")
col3.metric("Conversion Rate", f"{conversion_rate:.2%}")
col4.metric("Total Conversions", f"{total_conversions}")

# Revenue over time
st.markdown("### 📈 Daily Revenue")
fig_revenue = px.line(filtered_data, x="date", y="revenue", color="campaign_id", title="Revenue by Campaign")
st.plotly_chart(fig_revenue, use_container_width=True)

# ROI bar chart
summary_filtered = summary[summary["campaign_id"].isin(selected_campaigns)]
fig_roi = px.bar(summary_filtered, x="campaign_id", y="ROI", title="ROI by Campaign")
st.markdown("### 💸 ROI by Campaign")
st.plotly_chart(fig_roi, use_container_width=True)

# Summary table
st.markdown("### 📋 Campaign Summary Table")
st.dataframe(summary_filtered)

st.markdown("---")
st.markdown("Built with ❤️ using Streamlit, Pandas, and Plotly.")