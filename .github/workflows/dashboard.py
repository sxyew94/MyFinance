import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="MyFinance Portfolio Dashboard", layout="wide")

@st.cache_data(ttl=300)  # Refreshes cached CSVs every 5 minutes
def load_data():
    combined_df = pd.read_csv("data/processed/combined_df.csv")
    combined_summary = pd.read_csv("data/processed/combined_summary.csv")
    investment_summary = pd.read_csv("data/processed/investment_summary.csv")

    if "month_year" in combined_summary.columns:
        combined_summary["month_year"] = pd.to_datetime(combined_summary["month_year"])
        combined_summary = combined_summary.sort_values("month_year")

    return combined_df, combined_summary, investment_summary

combined_df, combined_summary, investment_summary = load_data()

# ==========================================
# Sidebar Filters
# ==========================================
st.sidebar.header("Filters")
filtered_df = combined_df.copy()

if "Brokers" in filtered_df.columns:
    brokers = sorted(filtered_df["Brokers"].dropna().unique())
    selected_brokers = st.sidebar.multiselect("Brokers", brokers, default=brokers)
    filtered_df = filtered_df[filtered_df["Brokers"].isin(selected_brokers)]

if "security_type" in filtered_df.columns:
    sec_types = sorted(filtered_df["security_type"].dropna().unique())
    selected_sec = st.sidebar.multiselect("Security Type", sec_types, default=sec_types)
    filtered_df = filtered_df[filtered_df["security_type"].isin(selected_sec)]

if "stock_type" in filtered_df.columns:
    sectors = sorted(filtered_df["stock_type"].dropna().unique())
    selected_sectors = st.sidebar.multiselect("Sector / Category", sectors, default=sectors)
    filtered_df = filtered_df[filtered_df["stock_type"].isin(selected_sectors)]

# ==========================================
# Header & Top KPIs
# ==========================================
# Pull Last Month's Ending Total Assets (second-to-last row in combined_summary)
last_month_assets = 0.0
prev_month_assets = 0.0
last_month_label = "Last Month"

if "ending_total_assets" in combined_summary.columns:
    valid_summary = combined_summary.dropna(subset=["ending_total_assets"]).copy()
    valid_summary["ending_total_assets"] = pd.to_numeric(valid_summary["ending_total_assets"], errors="coerce")
    valid_summary = valid_summary.dropna(subset=["ending_total_assets"])

    if len(valid_summary) >= 2:
        last_month_assets = valid_summary["ending_total_assets"].iloc[-2]
        prev_month_assets = valid_summary["ending_total_assets"].iloc[-3] if len(valid_summary) >= 3 else last_month_assets
        if "month_year" in valid_summary.columns:
            last_month_label = pd.to_datetime(valid_summary["month_year"].iloc[-2]).strftime("%b %Y")
    elif len(valid_summary) == 1:
        last_month_assets = valid_summary["ending_total_assets"].iloc[-1]
        prev_month_assets = last_month_assets

asset_delta = last_month_assets - prev_month_assets

k1.metric(f"Ending Total Assets ({last_month_label})", f"${last_month_assets:,.2f}", f"${asset_delta:+,.2f}")
k2.metric("Total Trades / Rows", f"{len(filtered_df):,}")
k3.metric("Win Rate", f"{win_rate:.1f}%")
k4.metric("Latest Fear & Greed", f"{latest_fg:.0f}" if latest_fg is not None else "N/A")

# ==========================================
# Dashboard Tabs
# ==========================================
tab1, tab2, tab3 = st.tabs(["Performance & Benchmark", "P&L Breakdown", "Raw Data Tables"])

with tab1:
    st.subheader("Portfolio vs. S&P 500 & Market Sentiment")
    if {"month_year", "SP500_Cumulative_R"}.issubset(combined_summary.columns):
        fig_sp = px.line(
            combined_summary.drop_duplicates("month_year"),
            x="month_year",
            y="SP500_Cumulative_R",
            title="S&P 500 Cumulative Return Over Time",
            labels={"month_year": "Date", "SP500_Cumulative_R": "Cumulative Return"},
        )
        fig_sp.update_yaxes(tickformat=".1%")
        st.plotly_chart(fig_sp, use_container_width=True)

    if {"month_year", "Fear_and_Greed_Index"}.issubset(combined_summary.columns):
        fig_fg = px.area(
            combined_summary.drop_duplicates("month_year"),
            x="month_year",
            y="Fear_and_Greed_Index",
            title="Crypto / Market Fear & Greed Index",
        )
        st.plotly_chart(fig_fg, use_container_width=True)

with tab2:
    c1, c2 = st.columns(2)
    with c1:
        if {"Brokers", "pl"}.issubset(filtered_df.columns):
            broker_pl = filtered_df.groupby("Brokers", as_index=False)["pl"].sum()
            fig_broker = px.bar(
                broker_pl, x="Brokers", y="pl", color="Brokers", title="P&L by Broker"
            )
            st.plotly_chart(fig_broker, use_container_width=True)

    with c2:
        if {"stock_type", "pl"}.issubset(filtered_df.columns):
            sector_pl = filtered_df.groupby("stock_type", as_index=False)["pl"].sum().sort_values("pl", ascending=False)
            fig_sector = px.bar(
                sector_pl, x="stock_type", y="pl", color="stock_type", title="P&L by Sector / Category"
            )
            st.plotly_chart(fig_sector, use_container_width=True)

    if {"stock", "pl"}.issubset(filtered_df.columns):
        top_tickers = (
            filtered_df.groupby("stock", as_index=False)["pl"]
            .sum()
            .sort_values("pl", ascending=False)
        )
        fig_tickers = px.bar(
            pd.concat([top_tickers.head(10), top_tickers.tail(10)]).drop_duplicates(),
            x="stock",
            y="pl",
            color=pd.concat([top_tickers.head(10), top_tickers.tail(10)]).drop_duplicates()["pl"] > 0,
            title="Top 10 Winners vs. Top 10 Losers",
        )
        st.plotly_chart(fig_tickers, use_container_width=True)

with tab3:
    st.subheader("Investment Summary (Google Sheet)")
    st.dataframe(investment_summary, use_container_width=True)
    st.subheader("Combined Monthly Summary")
    st.dataframe(combined_summary, use_container_width=True)
    st.subheader("All Transactions (Combined DF)")
    st.dataframe(filtered_df, use_container_width=True)
