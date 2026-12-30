import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="XY Finance", layout="wide")

# ==========================================
# Custom Deep Obsidian & Emerald Theme CSS
# ==========================================
st.markdown(
    """
    <style>
       /* App Background (#121212) */
    .stApp {
        background-color: #121212;
        color: #ECF3F0;
    }
    header[data-testid="stHeader"] {
        background-color: #121212;
    }
    h1, h2, h3, h4 {
        color: #ECF3F0 !important;
    }
    p, label, .stMarkdown {
        color: #8FA39A;
    }
    div[data-testid="stMetric"],
    div[data-testid="stPlotlyChart"],
    div[data-testid="stDataFrame"] {
        background-color: #111815;
        border: 1px solid #22302A;
        border-radius: 12px;
        padding: 16px;
    }
    div[data-testid="stMetricLabel"] p {
        color: #8FA39A !important;
        font-size: 0.9rem;
    }
    div[data-testid="stMetricValue"] {
        color: #ECF3F0 !important;
        font-weight: 700;
    }
    div[data-testid="stMetricDelta"] svg {
        fill: currentColor;
    }
    div[data-baseweb="select"] > div {
        background-color: #111815 !important;
        border: 1px solid #22302A !important;
        color: #ECF3F0 !important;
        border-radius: 8px;
    }
    div[data-baseweb="select"] > div:hover {
        background-color: #19231F !important;
        border-color: #34D399 !important;
    }
    ul[role="listbox"] {
        background-color: #111815 !important;
        border: 1px solid #22302A !important;
    }
    ul[role="listbox"] li:hover {
        background-color: #19231F !important;
    }
    button[data-baseweb="tab"] {
        color: #8FA39A !important;
        font-weight: 600;
    }
    button[data-baseweb="tab"]:hover {
        color: #34D399 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #10B981 !important;
        border-bottom-color: #10B981 !important;
    }
    hr {
        border-color: #22302A !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

def style_fig(fig):
    fig.update_layout(
        paper_bgcolor="#111815",
        plot_bgcolor="#111815",
        font=dict(color="#ECF3F0"),
        title_font=dict(color="#ECF3F0", size=16),
        legend=dict(font=dict(color="#8FA39A"), bgcolor="rgba(0,0,0,0)"),
        xaxis=dict(
            gridcolor="#22302A",
            zerolinecolor="#22302A",
            tickfont=dict(color="#8FA39A"),
            title_font=dict(color="#8FA39A"),
        ),
        yaxis=dict(
            gridcolor="#22302A",
            zerolinecolor="#22302A",
            tickfont=dict(color="#8FA39A"),
            title_font=dict(color="#8FA39A"),
        ),
    )
    return fig

# ==========================================
# Load Data & Exclude Current Month Globally
# ==========================================
@st.cache_data(ttl=300)
def load_data():
    monthly_df = pd.read_csv("data/processed/monthly_summary.csv")
    cpf_breakdown_df = pd.read_csv("data/processed/summary.csv")

    current_month_start = pd.Timestamp.today().to_period("M").to_timestamp()

    for df in (monthly_df, cpf_breakdown_df):
        if "Month_Year" in df.columns and "month_year" not in df.columns:
            df.rename(columns={"Month_Year": "month_year"}, inplace=True)
        if "month_year" in df.columns:
            df["month_year"] = pd.to_datetime(df["month_year"])

    monthly_df = (
        monthly_df[monthly_df["month_year"] < current_month_start]
        .sort_values("month_year", ascending=True)
        .reset_index(drop=True)
    )
    cpf_breakdown_df = (
        cpf_breakdown_df[cpf_breakdown_df["month_year"] < current_month_start]
        .sort_values("month_year", ascending=True)
        .reset_index(drop=True)
    )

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
        + monthly_df["saving"]
        + monthly_df["CPF"]
    )
    monthly_df["Target_Expense"] = monthly_df["salary"] * monthly_df["Expense_Ratio"]

    return monthly_df, cpf_breakdown_df

monthly_df, cpf_breakdown_df = load_data()

if monthly_df.empty:
    st.warning("No completed historical month data found.")
    st.stop()

# ==========================================
# Top Header & Inline Month Selector
# ==========================================
monthly_desc = monthly_df.sort_values("month_year", ascending=False).reset_index(drop=True)
month_options = monthly_desc["month_year"].dt.strftime("%b %Y").tolist()

title_col, filter_col = st.columns([3, 1])
with title_col:
    st.markdown(
        """
        <div style="padding-top: 4px; padding-bottom: 12px;">
            <div style="font-size: 1.55rem; font-weight: 700; font-style: italic; letter-spacing: -0.5px; margin-bottom: 14px;">
                <span style="color: #FFFFFF;">XY</span><span style="color: #1DB954;">Finance</span>
            </div>
            <div style="color: #FFFFFF; font-size: 2.6rem; font-weight: 800; line-height: 1.15;">
                Overview
            </div>
            <div style="color: #B3B3B3; font-size: 0.95rem; font-weight: 400; margin-top: 6px;">
                Track and manage your personal wealth at a glance
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with filter_col:
    st.markdown("<div style='height: 46px;'></div>", unsafe_allow_html=True)
    selected_month_str = st.selectbox(
        "Select Month",
        options=month_options,
        index=0,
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
        return f"S${diff:,.0f} (+{pct:.1f}% YTD vs {ytd_base_label})"
    return f"-S${abs(diff):,.0f} ({pct:.1f}% YTD vs {ytd_base_label})"

# ==========================================
# Top KPIs: Borderless Larger Assets + 3 Elevated Cards (Investments Excludes Broker Cash)
# ==========================================
assets_val = curr_row["Total_Assets"]
base_assets = ytd_base_row["Total_Assets"]
assets_diff = assets_val - base_assets
assets_pct = (assets_diff / base_assets * 100) if base_assets != 0 else 0.0

if assets_diff >= 0:
    ytd_color = "#10B981"
    ytd_bg = "rgba(16, 185, 129, 0.14)"
    ytd_arrow = "▲"
    ytd_text = f"+S${assets_diff:,.0f} (+{assets_pct:.1f}% YTD vs {ytd_base_label})"
else:
    ytd_color = "#F43F5E"
    ytd_bg = "rgba(244, 63, 94, 0.14)"
    ytd_arrow = "▼"
    ytd_text = f"-S${abs(assets_diff):,.0f} ({assets_pct:.1f}% YTD vs {ytd_base_label})"

inv_val = curr_row["ending_total_assets"]
base_inv = ytd_base_row["ending_total_assets"]

cpf_val = curr_row["CPF"]
base_cpf = ytd_base_row["CPF"]

sav_val = curr_row["saving"]
base_sav = ytd_base_row["saving"]

k1, k2, k3, k4 = st.columns([1.35, 1, 1, 1])

with k1:
    st.markdown(
        f"""
        <div style="padding: 8px 4px;">
            <div style="color: #8FA39A; font-size: 0.95rem; font-weight: 500; margin-bottom: 4px;">
                Assets ({selected_month_str})
            </div>
            <div style="color: #1DB954; font-size: 3.5rem; font-weight: 800; line-height: 1.1; margin-bottom: 10px;">
                S${assets_val:,.0f}
            </div>
            <div style="
                display: inline-block;
                background-color: {ytd_bg};
                color: {ytd_color};
                border-radius: 6px;
                padding: 4px 10px;
                font-size: 0.85rem;
                font-weight: 600;
            ">
                {ytd_arrow} {ytd_text}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with k2:
    st.metric(f"Investments ({selected_month_str})", f"S${inv_val:,.0f}", fmt_ytd_delta(inv_val, base_inv))

with k3:
    st.metric(f"CPF ({selected_month_str})", f"S${cpf_val:,.0f}", fmt_ytd_delta(cpf_val, base_cpf))

with k4:
    st.metric(f"Savings ({selected_month_str})", f"S${sav_val:,.0f}", fmt_ytd_delta(sav_val, base_sav))

st.divider()

# ==========================================
# Dashboard Tabs
# ==========================================
tab1, tab2, tab3 = st.tabs(["Total Assets & Cash Flow", "Portfolio & CPF Breakdown", "Raw Data Tables"])

with tab1:
    left, right = st.columns([3, 2])

    with left:
        # Stacked Area Chart showing Asset Distribution across month_year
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
            title="Total Assets Distribution Over Time (SGD)",
            labels={"month_year": "Month", "Amount_SGD": "Amount (SGD)"},
            color_discrete_map={
                "Investment Assets": "#10B981",
                "Broker Cash": "#34D399",
                "CPF (OA+SA+MA)": "#059669",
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
                "Investment Assets": "#10B981",
                "Broker Cash": "#34D399",
                "CPF (OA+SA+MA)": "#059669",
                "Bank Savings": "#F59E0B",
            },
        )
        fig_pie.update_traces(
            texttemplate="%{label}<br>S$%{value:,.0f} (%{percent})",
            textposition="inside",
            textfont=dict(color="#ECF3F0"),
        )
        fig_pie = style_fig(fig_pie)
        st.plotly_chart(fig_pie, use_container_width=True)

    # Monthly Salary vs. Actual Expense vs. Target Expense Budget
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
        x=monthly_df["month_year"],
        y=monthly_df["Target_Expense"],
        name="Target Expense Budget",
        line=dict(color="#F59E0B", width=2.5, dash="dash"),
    ))
    fig_cf = style_fig(fig_cf)
    fig_cf.update_layout(barmode="group", title="Monthly Salary vs. Actual & Target Expense (SGD)")
    st.plotly_chart(fig_cf, use_container_width=True)
