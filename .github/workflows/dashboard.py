import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="MyFinance Personal Wealth Dashboard", layout="wide")

@st.cache_data(ttl=300)
def load_data():
    monthly_df = pd.read_csv("data/processed/monthly_summary.csv")
    cpf_breakdown_df = pd.read_csv("data/processed/summary.csv")

    if "Month_Year" in cpf_breakdown_df.columns and "month_year" not in cpf_breakdown_df.columns:
        cpf_breakdown_df = cpf_breakdown_df.rename(columns={"Month_Year": "month_year"})

    for df in (monthly_df, cpf_breakdown_df):
        if "month_year" in df.columns:
            df["month_year"] = pd.to_datetime(df["month_year"])

    monthly_df = monthly_df.sort_values("month_year", ascending=True).reset_index(drop=True)
    if "month_year" in cpf_breakdown_df.columns:
        cpf_breakdown_df = cpf_breakdown_df.sort_values("month_year", ascending=True).reset_index(drop=True)

    # Ensure numeric columns exist and convert cleanly
    num_cols = [
        "ending_total_assets",
        "ending_cash_balance",
        "saving",
        "CPF",
        "salary",
        "Total_Expense",
        "Expense_Ratio",
    ]
    for col in num_cols:
        if col not in monthly_df.columns:
            monthly_df[col] = 0.0
        monthly_df[col] = pd.to_numeric(monthly_df[col], errors="coerce").fillna(0.0)

    # Total Assets = Ending Total Assets + Ending Cash Balance + Bank Savings + CPF
    monthly_df["Total_Assets"] = (
        monthly_df["ending_total_assets"]
        + monthly_df["ending_cash_balance"]
        + monthly_df["saving"]
        + monthly_df["CPF"]
    )
    monthly_df["Target_Expense"] = monthly_df["salary"] * monthly_df["Expense_Ratio"]

    return monthly_df, cpf_breakdown_df

monthly_df, cpf_breakdown_df = load_data()

if monthly_df.empty:
    st.warning("No data found in data/processed/monthly_investment_summary.csv.")
    st.stop()

# ==========================================
# Top Header & Inline Month Selector (Defaults to Last Month)
# ==========================================
monthly_desc = monthly_df.sort_values("month_year", ascending=False).reset_index(drop=True)
month_options = monthly_desc["month_year"].dt.strftime("%b %Y").tolist()
default_idx = 1 if len(month_options) >= 2 else 0

title_col, filter_col = st.columns([3, 1])
with title_col:
    st.title("MyFinance Personal Wealth Dashboard")
with filter_col:
    st.write("")
    selected_month_str = st.selectbox(
        "Select Month",
        options=month_options,
        index=default_idx,
    )

sel_idx = month_options.index(selected_month_str)
curr_row = monthly_desc.iloc[sel_idx]
prev_row = monthly_desc.iloc[sel_idx + 1] if (sel_idx + 1) < len(monthly_desc) else curr_row

# ==========================================
# Top KPI Cards
# ==========================================
assets_val = curr_row["Total_Assets"]
assets_delta = assets_val - prev_row["Total_Assets"]

inv_val = curr_row["ending_total_assets"] + curr_row["ending_cash_balance"]
inv_delta = inv_val - (prev_row["ending_total_assets"] + prev_row["ending_cash_balance"])

cpf_val = curr_row["CPF"]
cpf_delta = cpf_val - prev_row["CPF"]

sav_val = curr_row["saving"]
sav_delta = sav_val - prev_row["saving"]

k1, k2, k3, k4 = st.columns(4)
k1.metric(f"Assets ({selected_month_str})", f"S${assets_val:,.2f}", f"S${assets_delta:+,.2f}")
k2.metric(f"Investments + Broker Cash ({selected_month_str})", f"S${inv_val:,.2f}", f"S${inv_delta:+,.2f}")
k3.metric(f"CPF ({selected_month_str})", f"S${cpf_val:,.2f}", f"S${cpf_delta:+,.2f}")
k4.metric(f"Savings ({selected_month_str})", f"S${sav_val:,.2f}", f"S${sav_delta:+,.2f}")

st.divider()

# ==========================================
# Dashboard Tabs
# ==========================================
tab1, tab2, tab3 = st.tabs(["Total Assets & Cash Flow", "Portfolio vs. S&P 500", "Raw Data Tables"])

with tab1:
    left, right = st.columns([3, 2])

    with left:
        # Stacked Area Chart of all 4 Asset Components Over Time
        assets_melted = monthly_df.melt(
            id_vars=["month_year"],
            value_vars=["ending_total_assets", "ending_cash_balance", "CPF", "saving"],
            var_name="Category",
            value_name="Amount_SGD",
        )
        assets_melted["Category"] = assets_melted["Category"].replace({
            "ending_total_assets": "Investment Assets",
            "ending_cash_balance": "Broker Cash",
            "CPF": "CPF (OA+SA+MA)",
            "saving": "Bank Savings",
        })
        fig_assets = px.area(
            assets_melted,
            x="month_year",
            y="Amount_SGD",
            color="Category",
            title="Total Assets Growth Over Time (SGD)",
            labels={"month_year": "Month", "Amount_SGD": "Amount (SGD)"},
        )
        st.plotly_chart(fig_assets, use_container_width=True)

    with right:
        # Selected Month Asset Allocation Donut
        alloc_df = pd.DataFrame({
            "Category": ["Investment Assets", "Broker Cash", "CPF (OA+SA+MA)", "Bank Savings"],
            "Amount": [
                max(curr_row["ending_total_assets"], 0.0),
                max(curr_row["ending_cash_balance"], 0.0),
                max(curr_row["CPF"], 0.0),
                max(curr_row["saving"], 0.0),
            ],
        })
        fig_pie = px.pie(
            alloc_df,
            names="Category",
            values="Amount",
            hole=0.55,
            title=f"Asset Allocation ({selected_month_str})",
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    # Monthly Salary vs. Actual Expense vs. Target Expense Budget
    fig_cf = go.Figure()
    fig_cf.add_trace(go.Bar(x=monthly_df["month_year"], y=monthly_df["salary"], name="Salary"))
    fig_cf.add_trace(go.Bar(x=monthly_df["month_year"], y=monthly_df["Total_Expense"], name="Actual Expense"))
    fig_cf.add_trace(go.Scatter(
        x=monthly_df["month_year"],
        y=monthly_df["Target_Expense"],
        name="Target Expense Budget",
        line=dict(color="orange", dash="dash"),
    ))
    fig_cf.update_layout(barmode="group", title="Monthly Salary vs. Actual & Target Expense (SGD)")
    st.plotly_chart(fig_cf, use_container_width=True)

with tab2:
    # Overlay Portfolio Cumulative Return vs. S&P 500 Cumulative Return
    fig_perf = go.Figure()
    if "Cumulative_R" in monthly_df.columns:
        fig_perf.add_trace(go.Scatter(
            x=monthly_df["month_year"],
            y=monthly_df["Cumulative_R"],
            mode="lines+markers",
            name="My Portfolio Return",
        ))
    if "SP500_Cumulative_R" in monthly_df.columns:
        fig_perf.add_trace(go.Scatter(
            x=monthly_df["month_year"],
            y=monthly_df["SP500_Cumulative_R"],
            mode="lines",
            name="S&P 500 Return",
        ))
    fig_perf.update_layout(title="Portfolio Time-Weighted Return vs. S&P 500", yaxis_tickformat=".1%")
    st.plotly_chart(fig_perf, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        if {"month_year", "Brokers", "ending_total_assets"}.issubset(cpf_breakdown_df.columns):
            fig_brk = px.line(
                cpf_breakdown_df,
                x="month_year",
                y="ending_total_assets",
                color="Brokers",
                title="Assets by Broker Over Time (SGD)",
            )
            st.plotly_chart(fig_brk, use_container_width=True)

    with c2:
        if {"month_year", "Fear_and_Greed_Index"}.issubset(monthly_df.columns):
            fig_fg = px.area(
                monthly_df,
                x="month_year",
                y="Fear_and_Greed_Index",
                title="Market Fear & Greed Index",
            )
            st.plotly_chart(fig_fg, use_container_width=True)

with tab3:
    st.subheader("Monthly Total Assets & Summary")
    st.dataframe(monthly_desc, use_container_width=True)
    st.subheader("Broker-Level Investment Summary")
    st.dataframe(cpf_breakdown_df.sort_values("month_year", ascending=False), use_container_width=True)
