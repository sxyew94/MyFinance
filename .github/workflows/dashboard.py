import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="MyFinance Personal Wealth Dashboard", layout="wide")

# ==========================================
# Custom Dark-Slate & Sky-Cyan Theme CSS
# ==========================================
st.markdown(
    """
    <style>
    /* Deepest App Background */
    .stApp {
        background-color: #0B0F19;
        color: #F1F5F9;
    }
    header[data-testid="stHeader"] {
        background-color: #0B0F19;
    }

    /* Headings & Text */
    h1, h2, h3, h4 {
        color: #F1F5F9 !important;
    }
    p, label, .stMarkdown {
        color: #94A3B8;
    }

    /* Elevated Card / Widget Surface with 1px Border */
    div[data-testid="stMetric"],
    div[data-testid="stPlotlyChart"],
    div[data-testid="stDataFrame"] {
        background-color: #131A2A;
        border: 1px solid #232E42;
        border-radius: 12px;
        padding: 16px;
    }

    /* Metric Typography */
    div[data-testid="stMetricLabel"] p {
        color: #94A3B8 !important;
        font-size: 0.9rem;
    }
    div[data-testid="stMetricValue"] {
        color: #F1F5F9 !important;
        font-weight: 700;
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

    /* Subtle Divider */
    hr {
        border-color: #232E42 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Shared Plotly Dark Theme Helper
def style_fig(fig):
    fig.update_layout(
        paper_bgcolor="#131A2A",
        plot_bgcolor="#131A2A",
        font=dict(color="#F1F5F9"),
        title_font=dict(color="#F1F5F9", size=16),
        legend=dict(font=dict(color="#94A3B8"), bgcolor="rgba(0,0,0,0)"),
        xaxis=dict(gridcolor="#232E42", zerolinecolor="#232E42", tickfont=dict(color="#94A3B8"), title_font=dict(color="#94A3B8")),
        yaxis=dict(gridcolor="#232E42", zerolinecolor="#232E42", tickfont=dict(color="#94A3B8"), title_font=dict(color="#94A3B8")),
    )
    return fig

# ==========================================
# Load & Prepare Data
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

assets_val = curr_row["Total_Assets"]
ytd_diff = assets_val - ytd_base_row["Total_Assets"]
ytd_pct = (ytd_diff / ytd_base_row["Total_Assets"] * 100) if ytd_base_row["Total_Assets"] != 0 else 0.0

if ytd_diff >= 0:
    delta_color = "#10B981"  # Positive / Gain
    badge_bg = "rgba(16, 185, 129, 0.12)"
    arrow = "▲"
    diff_text = f"+S${ytd_diff:,.2f} (+{ytd_pct:.1f}%)"
else:
    delta_color = "#F43F5E"  # Negative / Loss
    badge_bg = "rgba(244, 63, 94, 0.12)"
    arrow = "▼"
    diff_text = f"-S${abs(ytd_diff):,.2f} ({ytd_pct:.1f}%)"

# ==========================================
# Top Section: Total Assets YTD Card + Asset Breakdown Pie Chart
# ==========================================
left_kpi, right_pie = st.columns([1, 2])

with left_kpi:
    st.markdown(
        f"""
        <div style="
            background-color: #131A2A;
            border: 1px solid #232E42;
            border-radius: 12px;
            padding: 24px;
            height: 332px;
            display: flex;
            flex-direction: column;
            justify-content: center;
        ">
            <div style="color: #94A3B8; font-size: 0.95rem; font-weight: 500; margin-bottom: 8px;">
                Total Assets ({selected_month_str})
            </div>
            <div style="color: #F1F5F9; font-size: 2.3rem; font-weight: 700; line-height: 1.2; margin-bottom: 14px;">
                S${assets_val:,.2f}
            </div>
            <div style="
                display: inline-block;
                background-color: {badge_bg};
                color: {delta_color};
                border: 1px solid {delta_color};
                border-radius: 8px;
                padding: 6px 12px;
                font-size: 0.9rem;
                font-weight: 600;
                width: fit-content;
            ">
                {arrow} {diff_text} YTD (vs {ytd_base_label})
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with right_pie:
    inv_val = max(curr_row["ending_total_assets"] + curr_row["ending_cash_balance"], 0.0)
    cpf_val = max(curr_row["CPF"], 0.0)
    sav_val = max(curr_row["saving"], 0.0)

    alloc_df = pd.DataFrame({
        "Category": ["Investments + Broker Cash", "CPF", "Savings"],
        "Amount": [inv_val, cpf_val, sav_val],
    })

    fig_pie = px.pie(
        alloc_df,
        names="Category",
        values="Amount",
        hole=0.48,
        title=f"Asset Allocation ({selected_month_str})",
        color="Category",
        color_discrete_map={
            "Investments + Broker Cash": "#38BDF8",
            "CPF": "#10B981",
            "Savings": "#F59E0B",
        },
    )
    fig_pie.update_traces(
        texttemplate="%{label}<br>S$%{value:,.2f} (%{percent})",
        textposition="inside",
        textfont=dict(color="#F1F5F9"),
        hovertemplate="%{label}: S$%{value:,.2f} (%{percent})<extra></extra>",
    )
    fig_pie = style_fig(fig_pie)
    fig_pie.update_layout(margin=dict(t=45, b=15, l=15, r=15), height=300)
    st.plotly_chart(fig_pie, use_container_width=True)

st.divider()

# ==========================================
# Dashboard Tabs
# ==========================================
tab1, tab2, tab3 = st.tabs(["Total Assets & Cash Flow", "Portfolio & CPF Breakdown", "Raw Data Tables"])

with tab1:
    # Stacked Area Chart of Asset Components Over Time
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
