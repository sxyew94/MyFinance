import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="XY Finance", layout="wide")

# ==========================================
# Custom Dark-Slate & Sky-Cyan Theme CSS
# ==========================================
st.markdown(
    """
    <style>
    /* App Background */
    .stApp {
        background-color: #0B0F19;
        color: #F1F5F9;
    }
    header[data-testid="stHeader"] {
        background-color: #0B0F19;
    }

    /* Headings & Labels */
    h1, h2, h3, h4 {
        color: #F1F5F9 !important;
    }
    p, label, .stMarkdown {
        color: #94A3B8;
    }

    /* Card / Widget Surface with Subtle 1px Border */
    div[data-testid="stMetric"],
    div[data-testid="stPlotlyChart"],
    div[data-testid="stDataFrame"] {
        background-color: #131A2A;
        border: 1px solid #232E42;
        border-radius: 12px;
        padding: 16px;
    }

    /* KPI Text & Delta Colors */
    div[data-testid="stMetricLabel"] p {
        color: #94A3B8 !important;
        font-size: 0.9rem;
    }
    div[data-testid="stMetricValue"] {
        color: #F1F5F9 !important;
        font-weight: 700;
    }
    div[data-testid="stMetricDelta"] svg {
        fill: currentColor;
    }

    /* Selectbox Styling */
    div[data-baseweb="select"] > div {
        background-color: #131A2A !important;
        border: 1px solid #232E42 !important;
        color: #F1F5F9 !important;
        border-radius: 8px;
    }

    /* Tabs Styling */
    button[data-baseweb="tab"] {
        color: #94A3B8 !important;
        font-weight: 600;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #38BDF8 !important;
        border-bottom-color: #38BDF8 !important;
    }

    /* Subtle Border / Divider */
    hr {
        border-color: #232E42 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

def style_fig(fig):
    fig.update_layout(
        paper_bgcolor="#131A2A",
        plot_bgcolor="#131A2A",
        font=dict(color="#F1F5F9"),
        title_font=dict(color="#F1F5F9", size=16),
        legend=dict(font=dict(color="#94A3B8"), bgcolor="rgba(0,0,0,0)"),
        xaxis=dict(
            gridcolor="#232E42",
            zerolinecolor="#232E42",
            tickfont=dict(color="#94A3B8"),
            title_font=dict(color="#94A3B8"),
        ),
        yaxis=dict(
            gridcolor="#232E42",
            zerolinecolor="#232E42",
            tickfont=dict(color="#94A3B8"),
            title_font=dict(color="#94A3B8"),
        ),
    )
    return fig

# ==========================================
# Load Data
# ==========================================
@st.cache_data(ttl=300)
def load_data():
    monthly_df = pd.read_csv("data/processed/monthly_summary.csv")
    cpf_breakdown_df = pd.read_csv("data/processed/summary.csv")

    for df in (monthly_df, cpf_breakdown_df):
        if "Month_Year" in df.columns and "month_year" not in df.columns:
            df.rename(columns={"Month_Year": "month_year"}, inplace=True)
        if "month_year" in df.columns:
            df["month_year"] = pd.to_datetime(df["month_year"])

    monthly_df = monthly_df.sort_values("month_year", ascending=True).reset_index(drop=True)
    cpf_breakdown_df = cpf_breakdown_df.sort_values("month_year", ascending=True).reset_index(drop=True)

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
    selected_month_str = st.selectbox(
        "Select Month",
        options=month_options,
        index=default_idx,
    )

sel_idx = month_options.index(selected_month_str)
curr_row = monthly_desc.iloc[sel_idx]
curr_date = curr_row["month_year"]
curr_year = curr_date.year

# ==========================================
# YTD Baseline Lookup (Dec of Previous Year, or Earliest Month of Current Year)
# ==========================================
prev_year_dec = monthly_df[
    (monthly_df["month_year"].dt.year == curr_year - 1)
    & (monthly_df["month_year"].dt.month == 12)
]
same_year_rows = monthly_df[
    (monthly_df["month_year"].dt.year == curr_year)
    & (monthly_df["month_year"] <= curr_date)
]

if not prev_year_dec.empty:
    ytd_base_row = prev_year_dec.iloc[-1]
elif not same_year_rows.empty:
    ytd_base_row = same_year_rows.iloc[0]
else:
    ytd_base_row = curr_row

ytd_base_label = ytd_base_row["month_year"].strftime("%b %Y")

def fmt_ytd_delta(curr_v, base_v):
    diff = curr_v - base_v
    pct = (diff / base_v * 100) if base_v != 0 else 0.0
    if diff >= 0:
        return f"S${diff:,.2f} (+{pct:.1f}% YTD vs {ytd_base_label})"
    return f"-S${abs(diff):,.2f} ({pct:.1f}% YTD vs {ytd_base_label})"

# ==========================================
# Top KPI Cards (Original 4 Cards with YTD Deltas)
# ==========================================
assets_val = curr_row["Total_Assets"]
base_assets = ytd_base_row["Total_Assets"]

inv_val = curr_row["ending_total_assets"] + curr_row["ending_cash_balance"]
base_inv = ytd_base_row["ending_total_assets"] + ytd_base_row["ending_cash_balance"]

cpf_val = curr_row["CPF"]
base_cpf = ytd_base_row["CPF"]

sav_val = curr_row["saving"]
base_sav = ytd_base_row["saving"]

k1, k2, k3, k4 = st.columns(4)
k1.metric(f"Assets ({selected_month_str})", f"S${assets_val:,.2f}", fmt_ytd_delta(assets_val, base_assets))
k2.metric(f"Investments + Broker Cash ({selected_month_str})", f"S${inv_val:,.2f}", fmt_ytd_delta(inv_val, base_inv))
k3.metric(f"CPF ({selected_month_str})", f"S${cpf_val:,.2f}", fmt_ytd_delta(cpf_val, base_cpf))
k4.metric(f"Savings ({selected_month_str})", f"S${sav_val:,.2f}", fmt_ytd_delta(sav_val, base_sav))

st.divider()

# ==========================================
# Dashboard Tabs
# ==========================================
tab1, tab2, tab3 = st.tabs(["Total Assets & Cash Flow", "Portfolio & CPF Breakdown", "Raw Data Tables"])

with tab1:
    left, right = st.columns([3, 2])

    with left:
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
            color_discrete_map={
                "Investment Assets": "#38BDF8",
                "Broker Cash": "#0284C7",
                "CPF (OA+SA+MA)": "#10B981",
                "Bank Savings": "#F59E0B",
            },
        )
        fig_assets = style_fig(fig_assets)
        st.plotly_chart(fig_assets, use_container_width=True)

    with right:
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
            color="Category",
            color_discrete_map={
                "Investment Assets": "#38BDF8",
                "Broker Cash": "#0284C7",
                "CPF (OA+SA+MA)": "#10B981",
                "Bank Savings": "#F59E0B",
            },
        )
        fig_pie.update_traces(
            texttemplate="%{label}<br>S$%{value:,.0f} (%{percent})",
            textposition="inside",
            textfont=dict(color="#F1F5F9"),
        )
        fig_pie = style_fig(fig_pie)
        st.plotly_chart(fig_pie, use_container_width=True)

    fig_cf = go.Figure()
    fig_cf.add_trace(go.Bar(
        x=monthly_df["month_year"],
        y=monthly_df["salary"],
        name="Salary",
        marker_color="#10B981",
    ))
    fig_cf.add_trace(go.Bar(
        x=monthly_df["month_year"],
        y=monthly_df["Total_Expense"],
        name="Actual Expense",
        marker_color="#F43F5E",
    ))
    fig_cf.add_trace(go.Scatter(
