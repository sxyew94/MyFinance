import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf
from plotly.subplots import make_subplots



st.set_page_config(page_title="XY Finance", layout="wide")

# ==========================================
# Neutral Charcoal & Crisp Off-White Theme CSS + Borderless Green Icon Dock
# ==========================================
st.markdown(
    """
    <style>
    /* Page Background (#121212) */
    .stApp {
        background-color: #121212;
        color: #F5F5F5;
    }
    header[data-testid="stHeader"] {
        background-color: #121212;
    }

    /* Headings & Labels */
    h1, h2, h3, h4 {
        color: #F5F5F5 !important;
    }
    p, label, .stMarkdown {
        color: #A3A3A3;
    }

    /* Card Fill (#181818), 1px Solid Border (#2A2A2A), Zero Internal Scrollbars */
    div[data-testid="stMetric"],
    div[data-testid="stPlotlyChart"],
    div[data-testid="stDataFrame"] {
        background-color: #181818;
        border: 1px solid #2A2A2A;
        border-radius: 12px;
        padding: 12px 16px;
        overflow: hidden;
    }

    /* Metric Typography */
    div[data-testid="stMetricLabel"] p {
        color: #A3A3A3 !important;
        font-size: 0.95rem;
    }
    div[data-testid="stMetricValue"] {
        color: #F5F5F5 !important;
        font-weight: 700;
    }
    div[data-testid="stMetricDelta"] svg {
        fill: currentColor;
    }

    /* Selectbox & Hover (#181818 fill, #2A2A2A border) */
    div[data-baseweb="select"] > div {
        background-color: #181818 !important;
        border: 1px solid #2A2A2A !important;
        color: #F5F5F5 !important;
        border-radius: 8px;
    }
    div[data-baseweb="select"] > div:hover {
        background-color: #222222 !important;
        border-color: #4ADE80 !important;
    }
    ul[role="listbox"] {
        background-color: #181818 !important;
        border: 1px solid #2A2A2A !important;
    }
    ul[role="listbox"] li:hover {
        background-color: #222222 !important;
    }

    /* Tabs Styling (Larger Font + Green Active Text & Bottom Bar) */
    div[data-testid="stTabs"] button[role="tab"] {
        color: #A3A3A3 !important;
        padding: 10px 18px !important;
    }
    div[data-testid="stTabs"] button[role="tab"] [data-testid="stMarkdownContainer"] p {
        font-size: 1.2rem !important;
        font-weight: 700 !important;
    }
    div[data-testid="stTabs"] button[role="tab"]:hover,
    div[data-testid="stTabs"] button[role="tab"]:hover p {
        color: #4ADE80 !important;
    }
    div[data-testid="stTabs"] button[role="tab"][aria-selected="true"],
    div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] p {
        color: #1DB954 !important;
    }
    div[data-testid="stTabs"] [data-baseweb="tab-highlight"] {
        background-color: #1DB954 !important;
        height: 3px !important;
    }

    /* Subtle Divider */
    hr {
        border-color: #2A2A2A !important;
    }

    /* ==========================================
       Floating Vertical Icon Dock (Distinct Green Icons + Main Page Visible)
       ========================================== */
    section[data-testid="stSidebar"] {
        background-color: transparent !important;
        border: none !important;
        border-right: none !important;
        box-shadow: none !important;
        min-width: 78px !important;
        max-width: 78px !important;
        width: 78px !important;
        padding: 18px 8px !important;
        overflow: visible !important;
        z-index: 999 !important;
    }

    section[data-testid="stSidebar"] > div:first-child,
    [data-testid="stSidebarContent"],
    [data-testid="stSidebarUserContent"] {
        overflow: visible !important;
    }

    section[data-testid="stSidebar"] > div:first-child {
        background-color: #181818 !important;
        border: 1px solid #2A2A2A !important;
        border-radius: 38px !important;
        padding: 20px 0 !important;
        height: calc(100vh - 36px) !important;
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.55);
        display: flex;
        flex-direction: column;
        align-items: center;
    }

    /* Hide ONLY sidebar header, collapse button & resize handle (NEVER + div!) */
    [data-testid="stSidebarHeader"],
    [data-testid="collapsedControl"],
    [data-testid="stSidebarResizeHandle"] {
        display: none !important;
    }

    /* Center radio buttons vertically */
    section[data-testid="stSidebar"] div[role="radiogroup"] {
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 20px;
        width: 100%;
    }

    /* Completely Hide Radio Circle Input & Dot */
    section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-of-type,
    section[data-testid="stSidebar"] div[role="radiogroup"] label input[type="radio"],
    section[data-testid="stSidebar"] div[role="radiogroup"] label > div:has(input) {
        display: none !important;
        width: 0 !important;
        height: 0 !important;
        opacity: 0 !important;
    }

    /* Borderless Icon Button Container */
    section[data-testid="stSidebar"] div[role="radiogroup"] label {
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        border-radius: 0 !important;
        width: 44px !important;
        height: 44px !important;
        padding: 0 !important;
        margin: 0 auto !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        cursor: pointer !important;
        position: relative !important;
        transition: transform 0.18s ease !important;
    }

    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
        transform: scale(1.14);
    }

    /* Hide text completely inside label */
    section[data-testid="stSidebar"] div[role="radiogroup"] label p,
    section[data-testid="stSidebar"] div[role="radiogroup"] label span {
        font-size: 0 !important;
        color: transparent !important;
        margin: 0 !important;
    }

    /* Base64 SVG Icon Layer (Muted Grey -> Bright Green on Hover/Active) */
    section[data-testid="stSidebar"] div[role="radiogroup"] label::before {
        content: "";
        display: block;
        width: 23px;
        height: 23px;
        background-color: #737373;
        -webkit-mask-size: contain;
        mask-size: contain;
        -webkit-mask-repeat: no-repeat;
        mask-repeat: no-repeat;
        -webkit-mask-position: center;
        mask-position: center;
        transition: background-color 0.2s ease, filter 0.2s ease;
    }

    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover::before,
    section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked)::before {
        background-color: #1DB954;
        filter: drop-shadow(0 0 6px rgba(29, 185, 84, 0.5));
    }

    /* 1. Overview (4-Square Grid) */
    section[data-testid="stSidebar"] div[role="radiogroup"] > *:nth-child(1)::before,
    section[data-testid="stSidebar"] div[role="radiogroup"] > *:nth-child(1) label::before {
        -webkit-mask-image: url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSJibGFjayIgc3Ryb2tlLXdpZHRoPSIyIj48cmVjdCB4PSIzIiB5PSIzIiB3aWR0aD0iNyIgaGVpZ2h0PSI3IiByeD0iMS41Ii8+PHJlY3QgeD0iMTQiIHk9IjMiIHdpZHRoPSI3IiBoZWlnaHQ9IjciIHJ4PSIxLjUiLz48cmVjdCB4PSIxNCIgeT0iMTQiIHdpZHRoPSI3IiBoZWlnaHQ9IjciIHJ4PSIxLjUiLz48cmVjdCB4PSIzIiB5PSIxNCIgd2lkdGg9IjciIGhlaWdodD0iNyIgcng9IjEuNSIvPjwvc3ZnPg==");
        mask-image: url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSJibGFjayIgc3Ryb2tlLXdpZHRoPSIyIj48cmVjdCB4PSIzIiB5PSIzIiB3aWR0aD0iNyIgaGVpZ2h0PSI3IiByeD0iMS41Ii8+PHJlY3QgeD0iMTQiIHk9IjMiIHdpZHRoPSI3IiBoZWlnaHQ9IjciIHJ4PSIxLjUiLz48cmVjdCB4PSIxNCIgeT0iMTQiIHdpZHRoPSI3IiBoZWlnaHQ9IjciIHJ4PSIxLjUiLz48cmVjdCB4PSIzIiB5PSIxNCIgd2lkdGg9IjciIGhlaWdodD0iNyIgcng9IjEuNSIvPjwvc3ZnPg==");
    }

    /* 2. Expense (Wallet / Card) */
    section[data-testid="stSidebar"] div[role="radiogroup"] > *:nth-child(2)::before,
    section[data-testid="stSidebar"] div[role="radiogroup"] > *:nth-child(2) label::before {
        -webkit-mask-image: url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSJibGFjayIgc3Ryb2tlLXdpZHRoPSIyIj48cmVjdCB4PSIyIiB5PSI1IiB3aWR0aD0iMjAiIGhlaWdodD0iMTQiIHJ4PSIyIi8+PGxpbmUgeDE9IjIiIHkxPSIxMCIgeDI9IjIyIiB5Mj0iMTAiLz48L3N2Zz4=");
        mask-image: url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSJibGFjayIgc3Ryb2tlLXdpZHRoPSIyIj48cmVjdCB4PSIyIiB5PSI1IiB3aWR0aD0iMjAiIGhlaWdodD0iMTQiIHJ4PSIyIi8+PGxpbmUgeDE9IjIiIHkxPSIxMCIgeDI9IjIyIiB5Mj0iMTAiLz48L3N2Zz4=");
    }

    /* 3. Investment (Bar Chart) */
    section[data-testid="stSidebar"] div[role="radiogroup"] > *:nth-child(3)::before,
    section[data-testid="stSidebar"] div[role="radiogroup"] > *:nth-child(3) label::before {
        -webkit-mask-image: url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSJibGFjayIgc3Ryb2tlLXdpZHRoPSIyLjIiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCI+PGxpbmUgeDE9IjE4IiB5MT0iMjAiIHgyPSIxOCIgeTI9IjEwIi8+PGxpbmUgeDE9IjEyIiB5MT0iMjAiIHgyPSIxMiIgeTI9IjQiLz48bGluZSB4MT0iNiIgeTE9IjIwIiB4Mj0iNiIgeTI9IjE0Ii8+PC9zdmc+");
        mask-image: url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSJibGFjayIgc3Ryb2tlLXdpZHRoPSIyLjIiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCI+PGxpbmUgeDE9IjE4IiB5MT0iMjAiIHgyPSIxOCIgeTI9IjEwIi8+PGxpbmUgeDE9IjEyIiB5MT0iMjAiIHgyPSIxMiIgeTI9IjQiLz48bGluZSB4MT0iNiIgeTE9IjIwIiB4Mj0iNiIgeTI9IjE0Ii8+PC9zdmc+");
    }

    /* 4. CPF (Bank / Pillars) */
    section[data-testid="stSidebar"] div[role="radiogroup"] > *:nth-child(4)::before,
    section[data-testid="stSidebar"] div[role="radiogroup"] > *:nth-child(4) label::before {
        -webkit-mask-image: url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSJibGFjayIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiPjxwb2x5Z29uIHBvaW50cz0iMTIgMiAyIDcgMjIgNyAxMiAyIi8+PGxpbmUgeDE9IjYiIHkxPSIxMCIgeDI9IjYiIHkyPSIxOCIvPjxsaW5lIHgxPSIxMCIgeTE9IjEwIiB4Mj0iMTAiIHkyPSIxOCIvPjxsaW5lIHgxPSIxNCIgeTE9IjEwIiB4Mj0iMTQiIHkyPSIxOCIvPjxsaW5lIHgxPSIxOCIgeTE9IjEwIiB4Mj0iMTgiIHkyPSIxOCIvPjxsaW5lIHgxPSIzIiB5MT0iMjEiIHgyPSIyMSIgeTI9IjIxIi8+PC9zdmc+");
        mask-image: url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSJibGFjayIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiPjxwb2x5Z29uIHBvaW50cz0iMTIgMiAyIDcgMjIgNyAxMiAyIi8+PGxpbmUgeDE9IjYiIHkxPSIxMCIgeDI9IjYiIHkyPSIxOCIvPjxsaW5lIHgxPSIxMCIgeTE9IjEwIiB4Mj0iMTAiIHkyPSIxOCIvPjxsaW5lIHgxPSIxNCIgeTE9IjEwIiB4Mj0iMTQiIHkyPSIxOCIvPjxsaW5lIHgxPSIxOCIgeTE9IjEwIiB4Mj0iMTgiIHkyPSIxOCIvPjxsaW5lIHgxPSIzIiB5MT0iMjEiIHgyPSIyMSIgeTI9IjIxIi8+PC9zdmc+");
    }

    /* 5. Projection (House) */
    section[data-testid="stSidebar"] div[role="radiogroup"] > *:nth-child(5)::before,
    section[data-testid="stSidebar"] div[role="radiogroup"] > *:nth-child(5) label::before {
        -webkit-mask-image: url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSJibGFjayIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiPjxwYXRoIGQ9Ik0zIDlsOS03IDkgN3YxMWEyIDIgMCAwIDEtMiAySDVhMiAyIDAgMCAxLTItMnoiLz48cG9seWxpbmUgcG9pbnRzPSI5IDIyIDkgMTIgMTUgMTIgMTUgMjIiLz48L3N2Zz4=");
        mask-image: url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSJibGFjayIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiPjxwYXRoIGQ9Ik0zIDlsOS03IDkgN3YxMWEyIDIgMCAwIDEtMiAySDVhMiAyIDAgMCAxLTItMnoiLz48cG9seWxpbmUgcG9pbnRzPSI5IDIyIDkgMTIgMTUgMTIgMTUgMjIiLz48L3N2Zz4=");
    }

    /* Floating Hover Tooltip Base (Only shows on hover) */
    section[data-testid="stSidebar"] div[role="radiogroup"] label::after {
        position: absolute;
        left: 58px;
        top: 50%;
        transform: translateY(-50%) translateX(-6px);
        background-color: #222222;
        color: #F5F5F5;
        border: 1px solid #2A2A2A;
        padding: 6px 12px;
        border-radius: 8px;
        font-size: 0.82rem;
        font-weight: 600;
        white-space: nowrap;
        pointer-events: none;
        opacity: 0;
        transition: opacity 0.18s ease, transform 0.18s ease;
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.55);
        z-index: 1000;
    }

    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover::after {
        opacity: 1;
        transform: translateY(-50%) translateX(0);
    }

    /* Hover Tooltip Titles (Attached strictly to label::after) */
    section[data-testid="stSidebar"] div[role="radiogroup"] > *:nth-child(1) label::after { content: "Overview"; }
    section[data-testid="stSidebar"] div[role="radiogroup"] > *:nth-child(2) label::after { content: "Expense"; }
    section[data-testid="stSidebar"] div[role="radiogroup"] > *:nth-child(3) label::after { content: "Investment"; }
    section[data-testid="stSidebar"] div[role="radiogroup"] > *:nth-child(4) label::after { content: "CPF"; }
    section[data-testid="stSidebar"] div[role="radiogroup"] > *:nth-child(5) label::after { content: "Projection"; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# Left Sidebar Menu (XY Logo + Icon-Only Dock)
# ==========================================
with st.sidebar:
    st.markdown(
        """
        <div style="
            display: flex;
            align-items: center;
            justify-content: center;
            margin: 2px auto 26px auto;
            font-size: 1.55rem;
            font-weight: 900;
            font-style: italic;
            letter-spacing: -1px;
            user-select: none;
        ">
            <span style="color: #F5F5F5;">X</span><span style="color: #1DB954; text-shadow: 0 0 10px rgba(29, 185, 84, 0.45);">Y</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    active_page = st.radio(
        "Navigation",
        options=[
            "📊  Overview",
            "💸  Expense",
            "📈  Investment",
            "🏦  CPF",
            "📋  Projection",
        ],
        label_visibility="collapsed",
    )


def style_fig(fig, height=340):
    fig.update_layout(
        paper_bgcolor="#181818",
        plot_bgcolor="#181818",
        height=height,
        margin=dict(t=60, b=25, l=15, r=15),
        font=dict(color="#F5F5F5"),
        title_font=dict(color="#F5F5F5", size=16),
        legend=dict(
            font=dict(color="#A3A3A3"),
            bgcolor="rgba(0,0,0,0)",
            orientation="h",
            yanchor="bottom",
            y=1.01,
            xanchor="left",
            x=0,
        ),
        xaxis=dict(
            gridcolor="#2A2A2A",
            zerolinecolor="#2A2A2A",
            tickfont=dict(color="#A3A3A3"),
            title_font=dict(color="#A3A3A3"),
        ),
        yaxis=dict(
            gridcolor="#2A2A2A",
            zerolinecolor="#2A2A2A",
            tickfont=dict(color="#A3A3A3"),
            title_font=dict(color="#A3A3A3"),
            tickformat=",.0f",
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
    expense_df = pd.read_csv("data/processed/gsheet_expense.csv")
    salary_df = pd.read_csv("data/processed/gsheet_salary.csv")
    er_df = pd.read_csv("data/processed/gsheet_expenseratio.csv")
    inv_summary_df = pd.read_csv("data/processed/brokers_monthly_summary.csv")
    cpf_cum_df = pd.read_csv("data/processed/cpf_grouped_monthly.csv")
    brokers_df = pd.read_csv("data/processed/brokers.csv")

    current_month_start = pd.Timestamp.today().to_period("M").to_timestamp()

    for df in (monthly_df, cpf_breakdown_df):
        if "Month_Year" in df.columns and "month_year" not in df.columns:
            df.rename(columns={"Month_Year": "month_year"}, inplace=True)
        if "month_year" in df.columns:
            df["month_year"] = pd.to_datetime(df["month_year"])

    if "month_year" in inv_summary_df.columns:
        inv_summary_df["month_year"] = pd.to_datetime(inv_summary_df["month_year"])
    for col in ["ending_total_assets", "ending_cash_balance"]:
        if col in inv_summary_df.columns:
            inv_summary_df[col] = pd.to_numeric(inv_summary_df[col], errors="coerce").fillna(0.0)

    if "Month_Year" in cpf_cum_df.columns and "month_year" not in cpf_cum_df.columns:
        cpf_cum_df.rename(columns={"Month_Year": "month_year"}, inplace=True)
    cpf_cum_df["month_year"] = pd.to_datetime(cpf_cum_df["month_year"])
    cpf_cum_df["Cumulative_Amount"] = pd.to_numeric(cpf_cum_df["Cumulative_Amount"], errors="coerce").fillna(0.0)
    cpf_cum_df = (
        cpf_cum_df
        .sort_values("month_year", ascending=True)
        .reset_index(drop=True)
    )

    for col in ["ending_total_assets", "ending_cash_balance", "Deposit(SGD)", "Withdraw(SGD)"]:
        if col in inv_summary_df.columns:
            inv_summary_df[col] = pd.to_numeric(inv_summary_df[col], errors="coerce").fillna(0.0)
        else:
            inv_summary_df[col] = 0.0
    for col in ["pl", "realized_p_l", "unrealized_p_l"]:
        if col in brokers_df.columns:
            brokers_df[col] = pd.to_numeric(brokers_df[col], errors="coerce").fillna(0.0)
        else:
            brokers_df[col] = 0.0

    # Exclude current in-progress month from Overview Asset KPIs
    monthly_df = (
        monthly_df[monthly_df["month_year"] < current_month_start]
        .sort_values("month_year", ascending=True)
        .reset_index(drop=True)
    )
    cpf_breakdown_df = (
        cpf_breakdown_df
        .sort_values("month_year", ascending=True)
        .reset_index(drop=True)
    )

    # Clean gsheet_expense.csv (KEEPING this current month)
    expense_df["Date"] = pd.to_datetime(expense_df["Date"], format="%m-%d-%Y", errors="coerce")
    expense_df["month_year"] = expense_df["Date"].dt.to_period("M").dt.to_timestamp()
    expense_df["Amount"] = pd.to_numeric(
        expense_df["Amount"].astype(str).str.replace(r"[^\d\.-]", "", regex=True),
        errors="coerce",
    ).fillna(0.0)
    expense_df = expense_df.dropna(subset=["month_year"]).sort_values("month_year").reset_index(drop=True)

    # Build full monthly expense + salary + expense ratio table (including current month)
    exp_mo = expense_df.groupby("month_year", as_index=False)["Amount"].sum().rename(columns={"Amount": "Total_Expense"})

    salary_df["Date"] = pd.to_datetime(salary_df["Date"], format="%m-%d-%Y", errors="coerce")
    salary_df["month_year"] = salary_df["Date"].dt.to_period("M").dt.to_timestamp()
    salary_df["Amount"] = pd.to_numeric(
        salary_df["Amount"].astype(str).str.replace(r"[^\d\.-]", "", regex=True),
        errors="coerce",
    ).fillna(0.0)
    sal_mo = salary_df.groupby("month_year", as_index=False)["Amount"].sum().rename(columns={"Amount": "salary"})

    er_df["Year"] = pd.to_numeric(er_df["Year"], errors="coerce").astype("Int64")
    er_df["Expense_Ratio"] = pd.to_numeric(
        er_df["Expense Ratio"].astype(str).str.replace(r"[^\d\.-]", "", regex=True),
        errors="coerce",
    ).fillna(0.0)

    exp_monthly_df = pd.merge(exp_mo, sal_mo, on="month_year", how="outer").fillna(0.0)
    exp_monthly_df["Year"] = exp_monthly_df["month_year"].dt.year.astype("Int64")
    exp_monthly_df = pd.merge(exp_monthly_df, er_df[["Year", "Expense_Ratio"]], on="Year", how="left").fillna(0.0)
    exp_monthly_df = exp_monthly_df.sort_values("month_year", ascending=True).reset_index(drop=True)

    # All-time cumulative budget surplus / overspend (including this month)
    exp_monthly_df["Budget_Limit"] = exp_monthly_df["Expense_Ratio"] * exp_monthly_df["salary"]
    exp_monthly_df["Monthly_Diff"] = exp_monthly_df["Budget_Limit"] - exp_monthly_df["Total_Expense"]
    exp_monthly_df["Cum_Overspend"] = exp_monthly_df["Monthly_Diff"].cumsum()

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

    monthly_df["Total_Assets"] = (
        monthly_df["ending_total_assets"]
        + monthly_df["saving"]
        + monthly_df["CPF"]
    )
    monthly_df["Target_Expense"] = monthly_df["salary"] * monthly_df["Expense_Ratio"]

    return monthly_df, cpf_breakdown_df, expense_df, exp_monthly_df, inv_summary_df, cpf_cum_df, brokers_df


monthly_df, cpf_breakdown_df, expense_df, exp_monthly_df, inv_summary_df, cpf_cum_df, brokers_df = load_data()


if monthly_df.empty:
    st.warning("No completed historical month data found.")
    st.stop()

monthly_desc = monthly_df.sort_values("month_year", ascending=False).reset_index(drop=True)

if active_page == "📊  Overview":
    month_options = monthly_desc["month_year"].dt.strftime("%b %Y").tolist()
    
    title_col, filter_col = st.columns([3, 1])
    with title_col:
        st.markdown(
            """
            <div style="padding-top: 4px; padding-bottom: 12px;">
                <div style="color: #F5F5F5; font-size: 2.6rem; font-weight: 800; line-height: 1.15;">
                    Overview
                </div>
                <div style="color: #A3A3A3; font-size: 0.95rem; font-weight: 400; margin-top: 6px;">
                    Track and manage your personal wealth at a glance
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with filter_col:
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
    # Top KPIs: Hero Figure + 3 Elevated Cards (#181818)
    # ==========================================
    assets_val = curr_row["Total_Assets"]
    base_assets = ytd_base_row["Total_Assets"]
    assets_diff = assets_val - base_assets
    assets_pct = (assets_diff / base_assets * 100) if base_assets != 0 else 0.0

    if assets_diff >= 0:
        ytd_color = "#4ADE80"
        ytd_bg = "rgba(29, 185, 84, 0.14)"
        ytd_arrow = "▲"
        ytd_text = f"+S${assets_diff:,.0f} (+{assets_pct:.1f}% YTD vs {ytd_base_label})"
    else:
        ytd_color = "#FB7185"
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
                </div>
                <div style="color: #1DB954; font-size: 4.0rem; font-weight: 800; line-height: 1.1; margin-bottom: 12px;">
                    S${assets_val:,.0f}
                </div>
                <div style="
                    display: inline-block;
                    background-color: {ytd_bg};
                    color: {ytd_color};
                    border-radius: 6px;
                    padding: 5px 12px;
                    font-size: 0.9rem;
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

    st.write("")

    # ==========================================
    # Main Overview Row: Total Assets Distribution (Left) + Asset & Margin Pie (Right)
    # ==========================================
    ov_left, ov_right = st.columns([1.55, 1.0])

    with ov_left:
        assets_melted = monthly_df.melt(
            id_vars=["month_year"],
            value_vars=["ending_total_assets", "CPF", "saving"],
            var_name="Category",
            value_name="Amount_SGD",
        )
        assets_melted["Category"] = assets_melted["Category"].replace({
            "ending_total_assets": "Investment",
            "CPF": "CPF",
            "saving": "Savings",
        })
        fig_assets = px.area(
            assets_melted,
            x="month_year",
            y="Amount_SGD",
            color="Category",
            title="Total Assets Distribution Over Time (SGD)",
            labels={"month_year": "Month", "Amount_SGD": "Amount (SGD)", "Category": ""},
            color_discrete_map={
                "Investment": "#1DB954",
                "CPF": "#4ADE80",
                "Savings": "#F59E0B",
            },
        )
        fig_assets.update_traces(hovertemplate="%{fullData.name}: S$%{y:,.0f}<extra></extra>")

        ye_df = monthly_df[
            (monthly_df["month_year"].dt.month == 12)
            | (monthly_df["month_year"] == monthly_df["month_year"].max())
        ].copy()
        ye_df["Year_End_Total"] = ye_df["ending_total_assets"] + ye_df["CPF"] + ye_df["saving"]

        fig_assets.add_trace(
            go.Scatter(
                x=ye_df["month_year"],
                y=ye_df["Year_End_Total"],
                mode="markers+text",
                text=ye_df["Year_End_Total"].apply(lambda v: f"S${v:,.0f}"),
                textposition="top left",
                cliponaxis=False,
                textfont=dict(color="#F5F5F5", size=15, family="sans-serif"),
                marker=dict(color="#F5F5F5", size=6),
                showlegend=False,
                hovertemplate="Year-End Total: S$%{y:,.0f}<extra></extra>",
            )
        )

        fig_assets = style_fig(fig_assets, height=360)
        max_y = (monthly_df["ending_total_assets"] + monthly_df["CPF"] + monthly_df["saving"]).max()
        fig_assets.update_layout(legend_title_text="", margin=dict(t=60, b=30, l=15, r=30))
        fig_assets.update_yaxes(tickprefix="S$", tickformat=",.0f", range=[0, max_y * 1.18])
        st.plotly_chart(fig_assets, use_container_width=True, config={"displayModeBar": False})

    with ov_right:
        # Match by Year-Month period (handles 2026-12-31 vs 2026-12-01 mismatch)
        inv_mo = inv_summary_df[
            inv_summary_df["month_year"].dt.to_period("M") == pd.Timestamp(curr_date).to_period("M")
        ].copy()
        inv_mo["Brokers_Clean"] = inv_mo["Brokers"].astype(str).str.strip().str.lower()

        non_crypto = inv_mo[inv_mo["Brokers_Clean"] != "crypto"]
        equities_raw = (non_crypto["ending_total_assets"] - non_crypto["ending_cash_balance"]).sum()

        crypto_rows = inv_mo[inv_mo["Brokers_Clean"] == "crypto"]
        crypto_raw = (crypto_rows["ending_total_assets"] - crypto_rows["ending_cash_balance"]).sum()

        cash_raw = curr_row["ending_cash_balance"] + curr_row["saving"]
        cpf_raw = curr_row["CPF"]

        raw_items = [
            ("Cash", cash_raw, "#F59E0B"),
            ("CPF", cpf_raw, "#4ADE80"),
            ("Equities", equities_raw, "#1DB954"),
            ("Crypto", crypto_raw, "#38BDF8"),
        ]

        pie_rows = []
        for name, val, default_col in raw_items:
            if val == 0:
                continue
            if val < 0:
                label_name = f"{name} (Margin)" if name == "Cash" else f"{name} (Negative)"
                signed_str = f"-S${abs(val):,.0f}"
                slice_col = "#FB7185"
            else:
                label_name = name
                signed_str = f"S${val:,.0f}"
                slice_col = default_col

            pie_rows.append({
                "Label": label_name,
                "Abs_Amount": abs(val),
                "Signed_Str": signed_str,
                "Color": slice_col,
            })

        asset_mix_df = pd.DataFrame(pie_rows)

        if not asset_mix_df.empty:
            fig_asset_pie = go.Figure(
                go.Pie(
                    labels=asset_mix_df["Label"],
                    values=asset_mix_df["Abs_Amount"],
                    hole=0.52,
                    marker=dict(
                        colors=asset_mix_df["Color"],
                        line=dict(color="#181818", width=2),
                    ),
                    customdata=asset_mix_df["Signed_Str"],
                    texttemplate="%{label}<br>(%{percent})",
                    textposition="outside",
                    textfont=dict(color="#F5F5F5", size=14),
                    outsidetextfont=dict(color="#F5F5F5", size=14),
                    hovertemplate="%{label}: %{customdata} (%{percent})<extra></extra>",
                )
            )
            fig_asset_pie = style_fig(fig_asset_pie, height=360)
            fig_asset_pie.update_layout(
                title=dict(
                    text=f"Asset & Margin Breakdown ({selected_month_str})",
                    font=dict(color="#F5F5F5", size=16),
                    x=0.02,
                    y=0.95,
                ),
                showlegend=False,
                margin=dict(t=65, b=40, l=70, r=70),
            )
            st.plotly_chart(fig_asset_pie, use_container_width=True, config={"displayModeBar": False})
    # ==========================================
    # Wealth Milestone Map + Next 3 Milestones Simulator
    # ==========================================
    if not monthly_df.empty and "month_year" in monthly_df.columns:
        ms_head_col, ms_toggle_col = st.columns([2.6, 1])
        with ms_head_col:
            st.markdown(
                "<div style='color:#F5F5F5; font-size:1.3rem; font-weight:700; margin-top: 24px; margin-bottom: 4px;'>"
                "Wealth Milestone Map &amp; Next 3 Targets"
                "</div>",
                unsafe_allow_html=True,
            )
        with ms_toggle_col:
            ms_basis = st.selectbox(
                "Milestone Basis",
                options=["Total Net Worth (Incl. CPF & Cash)", "Investment Portfolio Only"],
                index=0,
                key="ms_basis_select",
                label_visibility="collapsed",
            )

        ms_df = monthly_df.copy()
        ms_df["month_year"] = pd.to_datetime(ms_df["month_year"])
        ms_df = ms_df.sort_values("month_year").reset_index(drop=True)

        is_net_worth = ms_basis.startswith("Total Net Worth")
        val_col = "Total_Assets" if is_net_worth else "ending_total_assets"
        ms_df[val_col] = pd.to_numeric(ms_df[val_col], errors="coerce").fillna(0.0)
        ms_df = ms_df[ms_df[val_col] > 0].reset_index(drop=True)

        if not ms_df.empty:
            start_dt = ms_df["month_year"].iloc[0]
            latest_dt = ms_df["month_year"].iloc[-1]
            max_wealth = ms_df[val_col].max()
            step = 100_000
            max_tier = int(max_wealth // step) * step

            def fmt_duration(mos):
                if mos <= 0:
                    return "< 1 mo"
                yrs, rem_m = divmod(int(mos), 12)
                if yrs > 0 and rem_m > 0:
                    return f"{yrs}y {rem_m}m ({mos} mos)"
                elif yrs > 0:
                    return f"{yrs}y ({mos} mos)"
                return f"{mos} mos"

            # 1. Historical Milestones (Starting from S$100k -> S$200k+)
            milestone_rows = []
            first_hit = ms_df[ms_df[val_col] >= step]
            prev_dt = first_hit.iloc[0]["month_year"] if not first_hit.empty else start_dt

            for target in range(step * 2, max_tier + step, step):
                hit_rows = ms_df[ms_df[val_col] >= target]
                if not hit_rows.empty:
                    hit_row = hit_rows.iloc[0]
                    hit_dt = hit_row["month_year"]
                    hit_val = hit_row[val_col]

                    mos_taken = max((hit_dt.year - prev_dt.year) * 12 + (hit_dt.month - prev_dt.month), 1)
                    total_mos = max((hit_dt.year - start_dt.year) * 12 + (hit_dt.month - start_dt.month), 1)

                    milestone_rows.append({
                        "Milestone": f"S${target // 1000:,}k",
                        "Target_Num": target,
                        "Date_Hit": hit_dt.strftime("%b %Y"),
                        "Actual_Balance": hit_val,
                        "Months_Taken": mos_taken,
                        "Duration_Str": fmt_duration(mos_taken),
                        "Total_Months": total_mos,
                        "Total_Str": fmt_duration(total_mos),
                    })
                    prev_dt = hit_dt

            # 2. Extract Baseline Balances, 12M Salary/Expenses, CPF CON & Historical Return
            latest_row = ms_df.iloc[-1]
            curr_inv_cash = float(latest_row.get("ending_total_assets", 0.0) + latest_row.get("saving", 0.0))
            curr_cpf = float(latest_row.get("CPF", 0.0))
            curr_val = (curr_inv_cash + curr_cpf) if is_net_worth else curr_inv_cash

            rec_12_exp = exp_monthly_df.sort_values("month_year").tail(12) if not exp_monthly_df.empty else pd.DataFrame()
            avg_sal = (
                float(rec_12_exp["salary"].replace(0, pd.NA).dropna().mean())
                if not rec_12_exp.empty and rec_12_exp["salary"].notna().any()
                else float(latest_row.get("salary", 5000.0))
            )
            avg_exp = (
                float(rec_12_exp["Total_Expense"].mean())
                if not rec_12_exp.empty
                else float(latest_row.get("Total_Expense", 2000.0))
            )

            avg_cpf_con = 0.0
            if not cpf_breakdown_df.empty:
                b_tmp = cpf_breakdown_df.copy()
                b_tmp["month_year"] = pd.to_datetime(b_tmp["month_year"])
                b_tmp["Code"] = b_tmp["Code"].astype(str).str.strip().str.upper()
                b_tmp["Amount"] = pd.to_numeric(b_tmp["Amount"], errors="coerce").fillna(0.0)
                last_12_c = sorted(b_tmp["month_year"].dropna().unique())[-12:]
                if last_12_c:
                    avg_cpf_con = float(
                        b_tmp[(b_tmp["month_year"].isin(last_12_c)) & (b_tmp["Code"] == "CON")]["Amount"].sum()
                        / len(last_12_c)
                    )

            col_map = {c.lower().replace(" ", "_"): c for c in ms_df.columns}
            dep_c = col_map.get("deposit_sgd") or col_map.get("deposit(sgd)")
            wd_c = col_map.get("withdraw_sgd") or col_map.get("withdraw(sgd)")
            prev_c = col_map.get("previous_month_assets")
            if all([dep_c, wd_c, prev_c]):
                nf = pd.to_numeric(ms_df[dep_c], errors="coerce").fillna(0) - pd.to_numeric(ms_df[wd_c], errors="coerce").fillna(0)
                pa = pd.to_numeric(ms_df[prev_c], errors="coerce").fillna(0)
                ea = pd.to_numeric(ms_df["ending_total_assets"], errors="coerce").fillna(0)
                m_pl = ea - pa - nf
                cap = pa.where(pa > 0, nf) + (0.5 * nf).where(pa > 0, 0.0)
                m_ret = (m_pl / cap.replace(0, pd.NA)).fillna(0.0)
                geo_mo_ret = float((1 + m_ret).prod() ** (1 / max(len(m_ret), 1)) - 1)
                default_ann_ret = round(min(max(geo_mo_ret * 12 * 100, 4.0), 18.0), 1)
            else:
                default_ann_ret = 8.0

            ms_left, ms_right = st.columns([1.25, 1.25], gap="medium")

            # --- LEFT: Interactive Sliders + Next 3 Milestones Forecast ---
            with ms_left:
                st.markdown(
                    "<div style='color:#F5F5F5; font-size:1.05rem; font-weight:700; margin-bottom: 6px;'>"
                    "Next 3 Milestones Forecast"
                    "</div>",
                    unsafe_allow_html=True,
                )

                s_col1, s_col2 = st.columns(2, gap="small")
                with s_col1:
                    slider_exp = st.slider(
                        "Monthly Expenses (S$)",
                        min_value=0,
                        max_value=int(max(avg_sal * 1.2, 10000)),
                        value=int(round(avg_exp)),
                        step=100,
                        key="ms_exp_slider",
                    )
                with s_col2:
                    slider_ret = st.slider(
                        "Annual Inv. Return (%)",
                        min_value=0.0,
                        max_value=25.0,
                        value=float(default_ann_ret),
                        step=0.5,
                        key="ms_ret_slider",
                    )

                sim_monthly_invest = max(avg_sal - slider_exp, 0.0)
                cpf_caption = f" + <b>S${avg_cpf_con:,.0f}/mo</b> CPF CON" if is_net_worth else ""
                st.markdown(
                    f"<div style='color:#A3A3A3; font-size:0.8rem; margin-bottom: 10px;'>"
                    f"Salary: <b>S${avg_sal:,.0f}/mo</b> − Expenses: <b>S${slider_exp:,.0f}/mo</b> = "
                    f"<span style='color:#1DB954; font-weight:700;'>S${sim_monthly_invest:,.0f}/mo</span> invested{cpf_caption}"
                    f"</div>",
                    unsafe_allow_html=True,
                )

                # Simulate forward across the next 3 S$100k milestones
                next_3_targets = [max_tier + step * i for i in range(1, 4)]
                sim_inv = curr_inv_cash
                sim_cpf = curr_cpf
                r_inv_mo = (slider_ret / 100.0) / 12.0
                r_cpf_mo = 0.031 / 12.0

                forecast_results = []
                target_idx = 0
                months_elapsed = 0
                prev_hit_mo = 0

                while target_idx < len(next_3_targets) and months_elapsed < 240:
                    total_sim = (sim_inv + sim_cpf) if is_net_worth else sim_inv
                    while target_idx < len(next_3_targets) and total_sim >= next_3_targets[target_idx]:
                        t_val = next_3_targets[target_idx]
                        hit_dt_str = (pd.Timestamp(latest_dt) + pd.DateOffset(months=months_elapsed)).strftime("%b %Y")
                        step_mos = max(months_elapsed - prev_hit_mo, 1)
                        forecast_results.append({
                            "Target": f"S${t_val // 1000:,}k" if t_val < 1_000_000 else f"S${t_val / 1_000_000:.1f}M",
                            "Date": hit_dt_str,
                            "Step_Dur": fmt_duration(step_mos),
                            "Total_Dur": fmt_duration(months_elapsed),
                        })
                        prev_hit_mo = months_elapsed
                        target_idx += 1

                    months_elapsed += 1
                    sim_inv = sim_inv * (1 + r_inv_mo) + sim_monthly_invest
                    if is_net_worth:
                        sim_cpf = sim_cpf * (1 + r_cpf_mo) + avg_cpf_con
                # Fill any unreached within 20 years
                while target_idx < len(next_3_targets):
                    t_val = next_3_targets[target_idx]
                    forecast_results.append({
                        "Target": f"S${t_val // 1000:,}k" if t_val < 1_000_000 else f"S${t_val / 1_000_000:.1f}M",
                        "Date": "> 20 yrs",
                        "Step_Dur": "-",
                        "Total_Dur": "> 240 mos",
                    })
                    target_idx += 1

                # Render 3 stacked forecast cards
                for idx_f, f_item in enumerate(forecast_results):
                    border_col = "#1DB954" if idx_f == 0 else ("#38BDF8" if idx_f == 1 else "#A855F7")
                    st.markdown(
                        f"<div style='background-color: #181818; border-left: 4px solid {border_col}; border-radius: 10px; padding: 11px 15px; margin-bottom: 10px; display: flex; justify-content: space-between; align-items: center;'>"
                        f"  <div>"
                        f"    <div style='color: #A3A3A3; font-size: 0.76rem; margin-bottom: 2px;'>Milestone #{idx_f + 1}</div>"
                        f"    <div style='color: #F5F5F5; font-size: 1.3rem; font-weight: 800;'>{f_item['Target']}</div>"
                        f"  </div>"
                        f"  <div style='text-align: right;'>"
                        f"    <div style='color: {border_col}; font-size: 1.2rem; font-weight: 700;'>{f_item['Date']}</div>"
                        f"    <div style='color: #A3A3A3; font-size: 0.78rem; margin-top: 2px;'>+{f_item['Step_Dur']} • {f_item['Total_Dur']} from now</div>"
                        f"  </div>"
                        f"</div>",
                        unsafe_allow_html=True,
                    )

            # --- RIGHT: Historical Milestone Timeline + Next Milestone Progress ---
            with ms_right:
                if milestone_rows:
                    m_res_df = pd.DataFrame(milestone_rows)
                    min_mos = int(m_res_df["Months_Taken"].min())
                    next_target = max_tier + step
                    pct_to_next = min(max((curr_val - max_tier) / step * 100, 0.0), 100.0)
                    rem_to_next = max(next_target - curr_val, 0.0)

                    rows_html = []
                    for _, r in m_res_df.iloc[::-1].iterrows():
                        is_fastest = int(r["Months_Taken"]) == min_mos
                        badge = (
                            "<span style='background:rgba(29,185,84,0.18); color:#1DB954; padding:2px 6px; border-radius:4px; font-size:0.72rem; margin-left:6px;'>Fastest</span>"
                            if is_fastest
                            else ""
                        )
                        rows_html.append(
                            f"<tr>"
                            f"<td style='padding: 7px 6px; border: none; color: #1DB954; font-weight: 700;'>{r['Milestone']}{badge}</td>"
                            f"<td style='padding: 7px 6px; border: none; color: #F5F5F5; font-weight: 600;'>{r['Date_Hit']}</td>"
                            f"<td style='padding: 7px 6px; border: none; color: #38BDF8; font-weight: 600; text-align: right;'>{r['Duration_Str']}</td>"
                            f"<td style='padding: 7px 6px; border: none; color: #A3A3A3; text-align: right;'>{r['Total_Str']}</td>"
                            f"</tr>"
                        )

                    timeline_html = (
                        f"<div style='background-color: #181818; border-radius: 12px; padding: 14px 16px; height: 400px; max-height: 400px; box-sizing: border-box; display: flex; flex-direction: column; justify-content: space-between;'>"
                        f"  <div style='overflow-y: auto; flex: 1; min-height: 0;'>"
                        f"    <table style='width: 100%; border-collapse: collapse; border: none; font-size: 0.83rem;'>"
                        f"      <thead>"
                        f"        <tr style='color: #8E8E8E; font-size: 0.76rem; text-align: left;'>"
                        f"          <th style='padding: 6px; border: none;'>Milestone</th>"
                        f"          <th style='padding: 6px; border: none;'>Date Hit</th>"
                        f"          <th style='padding: 6px; border: none; text-align: right;'>Time Taken</th>"
                        f"          <th style='padding: 6px; border: none; text-align: right;'>From Start</th>"
                        f"        </tr>"
                        f"      </thead>"
                        f"      <tbody>{''.join(rows_html)}</tbody>"
                        f"    </table>"
                        f"  </div>"
                        f"  <div style='padding-top: 10px; border-top: 1px solid rgba(255,255,255,0.08); flex-shrink: 0;'>"
                        f"    <div style='display: flex; justify-content: space-between; font-size: 0.8rem; margin-bottom: 5px;'>"
                        f"      <span style='color: #A3A3A3;'>Next Milestone: <b style='color:#F5F5F5;'>S${next_target // 1000:,}k</b></span>"
                        f"      <span style='color: #1DB954; font-weight: 700;'>{pct_to_next:.1f}% (S${rem_to_next:,.0f} to go)</span>"
                        f"    </div>"
                        f"    <div style='width: 100%; height: 8px; background-color: #2A2A2A; border-radius: 999px; overflow: hidden;'>"
                        f"      <div style='width: {pct_to_next:.1f}%; height: 100%; background: linear-gradient(90deg, #1DB954, #4ADE80); border-radius: 999px;'></div>"
                        f"    </div>"
                        f"  </div>"
                        f"</div>"
                    )
                    st.markdown(timeline_html, unsafe_allow_html=True)
                else:
                    st.info("No milestones reached yet in the selected dataset.")


            # ==========================================
            # Forecast Next S$100k Milestone (Salary + Expenses + CPF + Investment Returns)
            # ==========================================
            latest_row = ms_df.iloc[-1]
            curr_inv_cash = float(latest_row.get("ending_total_assets", 0.0) + latest_row.get("saving", 0.0))
            curr_cpf = float(latest_row.get("CPF", 0.0))
            curr_val = curr_inv_cash + curr_cpf if is_net_worth else curr_inv_cash

            # 12M Avg Salary & Expenses
            rec_12_exp = exp_monthly_df.sort_values("month_year").tail(12) if not exp_monthly_df.empty else pd.DataFrame()
            avg_sal = (
                float(rec_12_exp["salary"].replace(0, pd.NA).dropna().mean())
                if not rec_12_exp.empty and rec_12_exp["salary"].notna().any()
                else float(latest_row.get("salary", 0.0))
            )
            avg_exp = (
                float(rec_12_exp["Total_Expense"].mean())
                if not rec_12_exp.empty
                else float(latest_row.get("Total_Expense", 0.0))
            )
            monthly_cash_savings = max(avg_sal - avg_exp, 0.0)

            # 12M Avg Total CPF CON (OA + SA + MA)
            avg_cpf_con = 0.0
            if not cpf_breakdown_df.empty:
                b_tmp = cpf_breakdown_df.copy()
                b_tmp["month_year"] = pd.to_datetime(b_tmp["month_year"])
                b_tmp["Code"] = b_tmp["Code"].astype(str).str.strip().str.upper()
                b_tmp["Amount"] = pd.to_numeric(b_tmp["Amount"], errors="coerce").fillna(0.0)
                last_12_c = sorted(b_tmp["month_year"].dropna().unique())[-12:]
                if last_12_c:
                    avg_cpf_con = float(
                        b_tmp[(b_tmp["month_year"].isin(last_12_c)) & (b_tmp["Code"] == "CON")]["Amount"].sum()
                        / len(last_12_c)
                    )

            # Historical Portfolio Annualized Return (fallback 8% if < 6 months)
            col_map = {c.lower().replace(" ", "_"): c for c in ms_df.columns}
            dep_c = col_map.get("deposit_sgd") or col_map.get("deposit(sgd)")
            wd_c = col_map.get("withdraw_sgd") or col_map.get("withdraw(sgd)")
            prev_c = col_map.get("previous_month_assets")
            if all([dep_c, wd_c, prev_c]):
                nf = pd.to_numeric(ms_df[dep_c], errors="coerce").fillna(0) - pd.to_numeric(ms_df[wd_c], errors="coerce").fillna(0)
                pa = pd.to_numeric(ms_df[prev_c], errors="coerce").fillna(0)
                ea = pd.to_numeric(ms_df["ending_total_assets"], errors="coerce").fillna(0)
                m_pl = ea - pa - nf
                cap = pa.where(pa > 0, nf) + (0.5 * nf).where(pa > 0, 0.0)
                m_ret = (m_pl / cap.replace(0, pd.NA)).fillna(0.0)
                geo_mo_ret = float((1 + m_ret).prod() ** (1 / max(len(m_ret), 1)) - 1)
                est_ann_ret = min(max(geo_mo_ret * 12, 0.04), 0.18)  # Bounded realistic 4%–18% p.a.
            else:
                est_ann_ret = 0.08

            # Simulate forward month-by-month to next S$100k target
            next_target = max_tier + step
            sim_inv = curr_inv_cash
            sim_cpf = curr_cpf
            r_inv_mo = est_ann_ret / 12.0
            r_cpf_mo = 0.031 / 12.0  # Blended ~3.1% CPF OA/SA/MA interest

            months_to_hit = 0
            while months_to_hit < 120:
                total_sim = (sim_inv + sim_cpf) if is_net_worth else sim_inv
                if total_sim >= next_target:
                    break
                months_to_hit += 1
                sim_inv = sim_inv * (1 + r_inv_mo) + monthly_cash_savings
                if is_net_worth:
                    sim_cpf = sim_cpf * (1 + r_cpf_mo) + avg_cpf_con

            est_hit_dt = (pd.Timestamp(latest_dt) + pd.DateOffset(months=months_to_hit)).strftime("%b %Y")
            pct_to_next = min(max((curr_val - max_tier) / step * 100, 0.0), 100.0)
            rem_to_next = max(next_target - curr_val, 0.0)

            if milestone_rows:
                m_res_df = pd.DataFrame(milestone_rows)

                ms_left, ms_right = st.columns([1.35, 1.15], gap="medium")

                # --- LEFT: Fixed Horizontal Bar Chart (Months Taken per S$100k) ---
                with ms_left:
                    min_mos = int(m_res_df["Months_Taken"].min())
                    bar_cols = [
                        "#1DB954" if int(m) == min_mos else "#38BDF8"
                        for m in m_res_df["Months_Taken"]
                    ]

                    fig_ms = go.Figure(
                        go.Bar(
                            x=m_res_df["Months_Taken"].tolist(),
                            y=m_res_df["Milestone"].tolist(),
                            orientation="h",
                            marker_color=bar_cols,
                            text=m_res_df["Duration_Str"].tolist(),
                            textposition="outside",
                            cliponaxis=False,
                            textfont=dict(color="#F5F5F5", size=12),
                            customdata=list(zip(m_res_df["Date_Hit"], m_res_df["Actual_Balance"])),
                            hovertemplate="<b>%{y} Milestone</b><br>Reached: %{customdata[0]} (S$%{customdata[1]:,.0f})<br>Time Taken: %{text}<extra></extra>",
                        )
                    )

                    max_x = float(m_res_df["Months_Taken"].max())
                    fig_ms = style_fig(fig_ms, height=400)
                    fig_ms.update_layout(
                        title=dict(
                            text="Time Taken to Reach Each +S$100k (Shorter = Faster)",
                            font=dict(color="#F5F5F5", size=14),
                            x=0.01,
                            y=0.96,
                        ),
                        xaxis=dict(title="Months Elapsed", range=[0, max_x * 1.35]),
                        yaxis=dict(title="", type="category"),
                        margin=dict(t=45, b=20, l=10, r=25),
                        showlegend=False,
                    )
                    st.plotly_chart(fig_ms, use_container_width=True, config={"displayModeBar": False})

                # --- RIGHT: Milestone Timeline + Forecasted Next S$100k Card ---
                with ms_right:
                    rows_html = []
                    for _, r in m_res_df.iloc[::-1].iterrows():
                        is_fastest = int(r["Months_Taken"]) == min_mos
                        badge = (
                            "<span style='background:rgba(29,185,84,0.18); color:#1DB954; padding:2px 6px; border-radius:4px; font-size:0.72rem; margin-left:6px;'>Fastest</span>"
                            if is_fastest
                            else ""
                        )
                # --- RIGHT: Milestone Timeline + Forecasted Next S$100k Card ---
                with ms_right:
                    rows_html = []
                    for _, r in m_res_df.iloc[::-1].iterrows():
                        is_fastest = int(r["Months_Taken"]) == min_mos
                        badge = (
                            "<span style='background:rgba(29,185,84,0.18); color:#1DB954; padding:2px 6px; border-radius:4px; font-size:0.72rem; margin-left:6px;'>Fastest</span>"
                            if is_fastest
                            else ""
                        )
                        rows_html.append(
                            f"<tr>"
                            f"<td style='padding: 7px 6px; border: none; color: #1DB954; font-weight: 700;'>{r['Milestone']}{badge}</td>"
                            f"<td style='padding: 7px 6px; border: none; color: #F5F5F5; font-weight: 600;'>{r['Date_Hit']}</td>"
                            f"<td style='padding: 7px 6px; border: none; color: #38BDF8; font-weight: 600; text-align: right;'>{r['Duration_Str']}</td>"
                            f"<td style='padding: 7px 6px; border: none; color: #A3A3A3; text-align: right;'>{r['Total_Str']}</td>"
                            f"</tr>"
                        )

                    cpf_note = f" + S${avg_cpf_con:,.0f}/mo CPF" if is_net_worth else ""
                    forecast_sub = (
                        f"Est. Hit: <b style='color:#38BDF8;'>{est_hit_dt}</b> (~{months_to_hit} mos) "
                        f"• Based on S${monthly_cash_savings:,.0f}/mo net savings{cpf_note} &amp; {est_ann_ret * 100:.1f}% p.a. inv return"
                    )

                    timeline_html = (
                        f"<div style='background-color: #181818; border-radius: 12px; padding: 14px 16px; height: 400px; max-height: 400px; box-sizing: border-box; display: flex; flex-direction: column; justify-content: space-between;'>"
                        f"  <div style='overflow-y: auto; flex: 1; min-height: 0;'>"
                        f"    <table style='width: 100%; border-collapse: collapse; border: none; font-size: 0.83rem;'>"
                        f"      <thead>"
                        f"        <tr style='color: #8E8E8E; font-size: 0.76rem; text-align: left;'>"
                        f"          <th style='padding: 6px; border: none;'>Milestone</th>"
                        f"          <th style='padding: 6px; border: none;'>Date Hit</th>"
                        f"          <th style='padding: 6px; border: none; text-align: right;'>Time Taken</th>"
                        f"          <th style='padding: 6px; border: none; text-align: right;'>From Start</th>"
                        f"        </tr>"
                        f"      </thead>"
                        f"      <tbody>{''.join(rows_html)}</tbody>"
                        f"    </table>"
                        f"  </div>"
                        f"  <div style='padding-top: 10px; border-top: 1px solid rgba(255,255,255,0.08); flex-shrink: 0;'>"
                        f"    <div style='display: flex; justify-content: space-between; font-size: 0.8rem; margin-bottom: 5px;'>"
                        f"      <span style='color: #A3A3A3;'>Next Milestone: <b style='color:#F5F5F5;'>S${next_target // 1000:,}k</b></span>"
                        f"      <span style='color: #1DB954; font-weight: 700;'>{pct_to_next:.1f}% (S${rem_to_next:,.0f} to go)</span>"
                        f"    </div>"
                        f"    <div style='width: 100%; height: 8px; background-color: #2A2A2A; border-radius: 999px; overflow: hidden; margin-bottom: 6px;'>"
                        f"      <div style='width: {pct_to_next:.1f}%; height: 100%; background: linear-gradient(90deg, #1DB954, #4ADE80); border-radius: 999px;'></div>"
                        f"    </div>"
                        f"    <div style='color: #A3A3A3; font-size: 0.74rem; line-height: 1.35;'>{forecast_sub}</div>"
                        f"  </div>"
                        f"</div>"
                    )
                    st.markdown(timeline_html, unsafe_allow_html=True)
            else:
                st.info("First S$100k milestone not reached yet in the selected dataset.")


elif active_page == "💸  Expense":
    if expense_df.empty:
        st.warning("No expense data found in data/processed/gsheet_expense.csv.")
    else:
        if "exp_sel_month" not in st.session_state:
            st.session_state["exp_sel_month"] = None
        if "exp_sel_cat" not in st.session_state:
            st.session_state["exp_sel_cat"] = None

        expense_df["Year"] = expense_df["month_year"].dt.year
        exp_years = sorted(expense_df["Year"].dropna().astype(int).unique(), reverse=True)

        this_year = pd.Timestamp.today().year
        default_yr_idx = exp_years.index(this_year) if this_year in exp_years else 0

        exp_head_col, exp_reset_col, exp_yr_col = st.columns([2.4, 0.8, 0.8])
        with exp_head_col:
            st.markdown(
                """
                <div style="padding-top: 4px; padding-bottom: 12px;">
                    <div style="color: #F5F5F5; font-size: 2.6rem; font-weight: 800; line-height: 1.15;">
                        Expense
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            active_tags = []
            if st.session_state["exp_sel_month"]:
                active_tags.append(f"Month: **{st.session_state['exp_sel_month']}**")
            if st.session_state["exp_sel_cat"]:
                active_tags.append(f"Category: **{st.session_state['exp_sel_cat']}**")
            if active_tags:
                st.caption("Filtered by " + " • ".join(active_tags) + " (double-click chart or click Reset)")

        with exp_reset_col:
            if st.session_state["exp_sel_month"] or st.session_state["exp_sel_cat"]:
                st.markdown("<div style='height: 24px;'></div>", unsafe_allow_html=True)
                if st.button("Reset Filters", use_container_width=True):
                    st.session_state["exp_sel_month"] = None
                    st.session_state["exp_sel_cat"] = None
                    st.rerun()

        with exp_yr_col:
            selected_exp_year = st.selectbox(
                "Expense Year",
                options=exp_years,
                index=default_yr_idx,
                key="exp_year_select",
                on_change=lambda: st.session_state.update({"exp_sel_month": None, "exp_sel_cat": None}),
            )

        sel_mo = st.session_state["exp_sel_month"]
        sel_cat = st.session_state["exp_sel_cat"]

        # Base year subsets
        curr_yr_all = expense_df[expense_df["Year"] == selected_exp_year].copy()
        prev_yr_all = expense_df[expense_df["Year"] == (selected_exp_year - 1)].copy()

        if sel_cat:
            curr_yr_cat_filtered = curr_yr_all[curr_yr_all["Category"] == sel_cat].copy()
            prev_yr_cat_filtered = prev_yr_all[prev_yr_all["Category"] == sel_cat].copy()
        else:
            curr_yr_cat_filtered = curr_yr_all
            prev_yr_cat_filtered = prev_yr_all

        if sel_mo:
            curr_yr_view = curr_yr_cat_filtered[
                curr_yr_cat_filtered["month_year"].dt.strftime("%b %Y") == sel_mo
            ].copy()
        else:
            curr_yr_view = curr_yr_cat_filtered

        # Include current month (<= current_month_start) for Avg Monthly Expense & YoY % Change
        current_month_start = pd.Timestamp.today().to_period("M").to_timestamp()
        curr_yr_completed = curr_yr_cat_filtered[curr_yr_cat_filtered["month_year"] <= current_month_start].copy()
        prev_yr_completed = prev_yr_cat_filtered[prev_yr_cat_filtered["month_year"] < current_month_start].copy()

        curr_months_count = max(curr_yr_completed["month_year"].nunique(), 1)
        curr_avg_monthly = curr_yr_completed["Amount"].sum() / curr_months_count

        prev_months_count = prev_yr_completed["month_year"].nunique()
        prev_avg_monthly = (prev_yr_completed["Amount"].sum() / prev_months_count) if prev_months_count > 0 else 0.0

        exp_diff = curr_avg_monthly - prev_avg_monthly
        exp_pct = (exp_diff / prev_avg_monthly * 100) if prev_avg_monthly != 0 else 0.0

        if prev_months_count == 0:
            exp_delta_color = "#A3A3A3"
            exp_delta_bg = "rgba(163, 163, 163, 0.14)"
            exp_arrow = "•"
            exp_delta_text = f"No {selected_exp_year - 1} baseline data"
        elif exp_diff > 0:
            exp_delta_color = "#FB7185"
            exp_delta_bg = "rgba(244, 63, 94, 0.14)"
            exp_arrow = "▲"
            exp_delta_text = f"+S${exp_diff:,.0f} (+{exp_pct:.1f}% vs {selected_exp_year - 1})"
        else:
            exp_delta_color = "#4ADE80"
            exp_delta_bg = "rgba(29, 185, 84, 0.14)"
            exp_arrow = "▼"
            exp_delta_text = f"-S${abs(exp_diff):,.0f} ({exp_pct:.1f}% vs {selected_exp_year - 1})"

        # ==========================================
        # Build Past 12 Months Data (Grey out months not in selected_exp_year)
        # ==========================================
        valid_exp_mo = exp_monthly_df[exp_monthly_df["month_year"] <= current_month_start].sort_values("month_year")
        yr_monthly_df = (
            valid_exp_mo[valid_exp_mo["month_year"].dt.year <= selected_exp_year]
            .tail(12)
            .reset_index(drop=True)
        )

        fig_mo_exp = None
        if not yr_monthly_df.empty:
            yr_monthly_df["Month_Label"] = yr_monthly_df["month_year"].dt.strftime("%b %Y")
            yr_monthly_df["Is_Selected_Yr"] = yr_monthly_df["month_year"].dt.year == selected_exp_year

            if sel_cat:
                cat_mo_map = (
                    expense_df[expense_df["Category"] == sel_cat]
                    .groupby("month_year")["Amount"]
                    .sum()
                    .to_dict()
                )
                yr_monthly_df["Plot_Expense"] = yr_monthly_df["month_year"].map(cat_mo_map).fillna(0.0)
            else:
                yr_monthly_df["Plot_Expense"] = yr_monthly_df["Total_Expense"]

            month_bar_colors = []
            for _, row in yr_monthly_df.iterrows():
                is_same_yr = row["Is_Selected_Yr"]
                is_clicked = (sel_mo is not None) and (row["Month_Label"] == sel_mo)

                if not is_same_yr and not is_clicked:
                    # Grey out months from prior years
                    month_bar_colors.append("#2E2E2E")
                else:
                    if sel_cat:
                        base_c = "#1DB954"
                    else:
                        base_c = "#FB7185" if row["Plot_Expense"] > row["Budget_Limit"] else "#1DB954"
                    month_bar_colors.append(base_c if (sel_mo is None or is_clicked) else "#2A2A2A")

            bar_text_colors = [
                "#F5F5F5" if (row["Is_Selected_Yr"] or row["Month_Label"] == sel_mo) else "#737373"
                for _, row in yr_monthly_df.iterrows()
            ]

            fig_mo_exp = go.Figure()
            fig_mo_exp.add_trace(
                go.Bar(
                    x=yr_monthly_df["Month_Label"],
                    y=yr_monthly_df["Plot_Expense"],
                    name=sel_cat if sel_cat else "Actual Expense",
                    marker_color=month_bar_colors,
                    text=yr_monthly_df["Plot_Expense"].apply(lambda v: f"S${v:,.0f}"),
                    textposition="outside",
                    cliponaxis=False,
                    textfont=dict(color=bar_text_colors, size=11),
                    customdata=yr_monthly_df["Budget_Limit"],
                    hovertemplate=(
                        "%{x}<br>"
                        "Spend: S$%{y:,.0f}<br>"
                        "Total Budget Limit: S$%{customdata:,.0f}<extra></extra>"
                    ),
                )
            )
            if not sel_cat:
                fig_mo_exp.add_trace(
                    go.Scatter(
                        x=yr_monthly_df["Month_Label"],
                        y=yr_monthly_df["Budget_Limit"],
                        name="Budget Limit (Salary × Expense Ratio)",
                        mode="lines+markers",
                        line=dict(color="#F59E0B", width=2, dash="dash"),
                        marker=dict(color="#F59E0B", size=6),
                        hovertemplate="%{x} Budget Limit: S$%{y:,.0f}<extra></extra>",
                    )
                )
            fig_mo_exp = style_fig(fig_mo_exp, height=360)
            max_mo_y = max(
                yr_monthly_df["Plot_Expense"].max(),
                0 if sel_cat else yr_monthly_df["Budget_Limit"].max(),
                100,
            )
            mo_title = (
                f"Monthly {sel_cat} Spend (Past 12M • {selected_exp_year} Highlighted)"
                if sel_cat
                else f"Monthly Expenses vs. Budget Limit (Past 12M • {selected_exp_year} Highlighted)"
            )
            fig_mo_exp.update_layout(
                title=mo_title,
                xaxis_title="Month",
                yaxis_title="Amount (SGD)",
                margin=dict(t=60, b=30, l=15, r=15),
                legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0),
                yaxis=dict(tickprefix="S$", tickformat=",.0f", range=[0, max_mo_y * 1.18]),
            )

        # ==========================================
        # ROW 1: Left Column (KPI + 12M Cumulative Line) | Right Column (Interactive 12M Monthly Bar)
        # ==========================================
        r1_left, r1_right = st.columns([1.15, 2.35])

        with r1_left:
            # 1. Avg Monthly Expense (borderless hero KPI for selected year)
            kpi_scope = f" • {sel_cat}" if sel_cat else ""
            avg_val_color = "#FB7185" if exp_diff > 0 else ("#1DB954" if exp_diff < 0 else "#F5F5F5")

            st.markdown(
                f"<div style='padding: 8px 4px; margin-bottom: 10px;'>"
                f"  <div style='color: #A3A3A3; font-size: 1.0rem; font-weight: 500; margin-bottom: 6px;'>Avg Monthly Expense ({selected_exp_year}{kpi_scope})</div>"
                f"  <div style='color: {avg_val_color}; font-size: 3.1rem; font-weight: 800; line-height: 1.1; margin-bottom: 10px;'>S${curr_avg_monthly:,.0f}</div>"
                f"  <div style='display: inline-block; background-color: {exp_delta_bg}; color: {exp_delta_color}; border-radius: 6px; padding: 4px 10px; font-size: 0.85rem; font-weight: 600;'>{exp_arrow} {exp_delta_text}</div>"
                f"</div>",
                unsafe_allow_html=True,
            )

            # 2. Past 12 Months Cumulative Budget Sparkline (Grey out non-selected year)
            if not yr_monthly_df.empty:
                latest_cum = yr_monthly_df["Cum_Overspend"].iloc[-1]
                latest_mo_label = yr_monthly_df["Month_Label"].iloc[-1]
                latest_color = "#4ADE80" if latest_cum >= 0 else "#FB7185"
                latest_prefix = "+" if latest_cum > 0 else ("-" if latest_cum < 0 else "")
                latest_str = f"{latest_prefix}S${abs(latest_cum):,.0f}"

                pt_colors = [
                    ("#4ADE80" if r["Cum_Overspend"] >= 0 else "#FB7185") if r["Is_Selected_Yr"] else "#525252"
                    for _, r in yr_monthly_df.iterrows()
                ]
                pt_labels = [""] * (len(yr_monthly_df) - 1) + [latest_str]
                pt_sizes = [10 if ok else 6 for ok in yr_monthly_df["Is_Selected_Yr"]]

                fig_cum_exp = go.Figure()
                fig_cum_exp.add_hline(y=0, line_dash="dash", line_color="#A3A3A3", line_width=1.2)
                fig_cum_exp.add_trace(
                    go.Scatter(
                        x=yr_monthly_df["Month_Label"],
                        y=yr_monthly_df["Cum_Overspend"],
                        mode="lines+markers+text",
                        line=dict(color="#525252", width=2.2),
                        marker=dict(color=pt_colors, size=pt_sizes, line=dict(color="#181818", width=1.2)),
                        text=pt_labels,
                        textposition="middle left",
                        textfont=dict(color=latest_color, size=22, family="sans-serif"),
                        customdata=yr_monthly_df["Monthly_Diff"],
                        hovertemplate="%{x}<br>Monthly Diff: S$%{customdata:+,.0f}<br>All-Time Cumulative: S$%{y:+,.0f}<extra></extra>",
                    )
                )

                # Highlight line segment for selected_exp_year in green/red
                sel_pts = yr_monthly_df[yr_monthly_df["Is_Selected_Yr"]]
                if len(sel_pts) >= 2:
                    fig_cum_exp.add_trace(
                        go.Scatter(
                            x=sel_pts["Month_Label"],
                            y=sel_pts["Cum_Overspend"],
                            mode="lines",
                            line=dict(color=latest_color, width=3),
                            hoverinfo="skip",
                        )
                    )

                fig_cum_exp = style_fig(fig_cum_exp, height=195)
                min_cum = min(yr_monthly_df["Cum_Overspend"].min(), 0)
                max_cum = max(yr_monthly_df["Cum_Overspend"].max(), 0)
                cum_pad = max((max_cum - min_cum) * 0.35, 300)
                fig_cum_exp.update_layout(
                    title=dict(
                        text=f"Cumulative Budget (Past 12M • {latest_mo_label}: <span style='color:{latest_color};'>{latest_str}</span>)",
                        font=dict(size=14),
                    ),
                    margin=dict(t=42, b=10, l=10, r=15),
                    xaxis=dict(visible=False),
                    yaxis=dict(visible=False, range=[min_cum - cum_pad, max_cum + cum_pad]),
                    showlegend=False,
                )
                st.plotly_chart(fig_cum_exp, use_container_width=True, config={"displayModeBar": False})


                # ==========================================
                # Annual Actual Expense Ratio (Total_Expense / Salary) Line Chart (2023+)
                # ==========================================
                er_calc_df = monthly_df[monthly_df["month_year"].dt.year > 2022].copy()
                er_calc_df["Year"] = er_calc_df["month_year"].dt.year.astype(int)
            
                annual_er = (
                    er_calc_df.groupby("Year", as_index=False)
                    .agg(
                        Total_Expense=("Total_Expense", "sum"),
                        Total_Salary=("salary", "sum"),
                        Target_Ratio=("Expense_Ratio", "mean"),
                    )
                    .sort_values("Year", ascending=True)
                    .reset_index(drop=True)
                )
                annual_er = annual_er[annual_er["Total_Salary"] > 0].copy()
                annual_er["Actual_Expense_Ratio"] = annual_er["Total_Expense"] / annual_er["Total_Salary"]
                annual_er["Year_Str"] = annual_er["Year"].astype(str)
            
                if not annual_er.empty:
                    fig_er = go.Figure()
            
                    fig_er.add_trace(
                        go.Scatter(
                            x=annual_er["Year_Str"],
                            y=annual_er["Actual_Expense_Ratio"],
                            mode="lines+markers+text",
                            name="Actual Expense Ratio",
                            line=dict(color="#1DB954", width=3),
                            marker=dict(color="#4ADE80", size=9),
                            text=annual_er["Actual_Expense_Ratio"].apply(lambda v: f"{v:.1%}"),
                            textposition="top center",
                            textfont=dict(color="#F5F5F5", size=15, family="sans-serif"),
                            customdata=annual_er[["Total_Expense", "Total_Salary"]],
                            hovertemplate=(
                                "Year %{x}<br>"
                                "Actual Ratio: %{y:.1%}<br>"
                                "Total Expense: S$%{customdata[0]:,.0f}<br>"
                                "Total Salary: S$%{customdata[1]:,.0f}<extra></extra>"
                            ),
                        )
                    )
            
                    if annual_er["Target_Ratio"].sum() > 0:
                        fig_er.add_trace(
                            go.Scatter(
                                x=annual_er["Year_Str"],
                                y=annual_er["Target_Ratio"],
                                mode="lines+markers",
                                name="Target Expense Ratio",
                                line=dict(color="#F59E0B", width=2, dash="dash"),
                                marker=dict(color="#F59E0B", size=6),
                                hovertemplate="Year %{x} Target Ratio: %{y:.1%}<extra></extra>",
                            )
                        )
            
                    fig_er = style_fig(fig_er, height=270)
                    max_er = max(annual_er["Actual_Expense_Ratio"].max(), annual_er["Target_Ratio"].max(), 0.5)
                    fig_er.update_layout(
                        title="Annual Expense Ratio (Total Expense ÷ Salary • 2023+)",
                        xaxis_title="Year",
                        yaxis_title="Expense Ratio",
                        margin=dict(t=60, b=30, l=15, r=20),
                        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0),
                        yaxis=dict(tickformat=".0%", range=[0, max_er * 1.24]),
                    )
                    st.plotly_chart(fig_er, use_container_width=True, config={"displayModeBar": False})


            # 3. Needs vs. Wants × Fix vs. Variable Donut + Breakdown Notes Directly Below
            curr_yr_view["Budget_Clean"] = curr_yr_view["Budget"].astype(str).str.strip().str.title()
            curr_yr_view["Type_Clean"] = curr_yr_view["Type"].astype(str).str.strip().str.title()
            curr_yr_view["Segment"] = curr_yr_view["Budget_Clean"] + " • " + curr_yr_view["Type_Clean"]

            seg_summary = (
                curr_yr_view.groupby("Segment", as_index=False)["Amount"]
                .sum()
                .sort_values("Amount", ascending=False)
                .reset_index(drop=True)
            )
            total_view_spend = seg_summary["Amount"].sum()
            seg_summary["Pct"] = (seg_summary["Amount"] / total_view_spend * 100) if total_view_spend > 0 else 0.0

            seg_categories = {}
            for seg_name, grp in curr_yr_view[curr_yr_view["Amount"] > 0].groupby("Segment"):
                cats = grp.groupby("Category")["Amount"].sum().sort_values(ascending=False).index.tolist()
                seg_categories[seg_name] = ", ".join(cats) if cats else "None"

            seg_color_map = {
                "Needs • Fix": "#1DB954",
                "Needs • Variable": "#4ADE80",
                "Wants • Fix": "#F59E0B",
                "Wants • Variable": "#FB7185",
            }

            pie_scope = sel_mo if sel_mo else str(selected_exp_year)
            fig_seg = px.pie(
                seg_summary[seg_summary["Amount"] > 0],
                names="Segment",
                values="Amount",
                hole=0.52,
                title=f"Needs vs. Wants × Fix vs. Variable ({pie_scope})",
                color="Segment",
                color_discrete_map=seg_color_map,
            )
            fig_seg.update_traces(
                textinfo="none",
                marker=dict(line=dict(color="#181818", width=2)),
                hovertemplate="%{label}: S$%{value:,.0f} (%{percent})<extra></extra>",
            )
            fig_seg = style_fig(fig_seg, height=290)
            fig_seg.update_layout(
                showlegend=False,
                margin=dict(t=65, b=10, l=20, r=20),
                annotations=[
                    dict(
                        text=f"<b>S${total_view_spend:,.0f}</b><br><span style='font-size:11px;color:#A3A3A3;'>Total</span>",
                        x=0.5,
                        y=0.5,
                        font=dict(size=15, color="#F5F5F5"),
                        showarrow=False,
                    )
                ],
            )
            st.plotly_chart(fig_seg, use_container_width=True, config={"displayModeBar": False})

            for _, row in seg_summary.iterrows():
                seg_label = row["Segment"]
                pct_val = row["Pct"]
                amt_val = row["Amount"]
                dot_color = seg_color_map.get(seg_label, "#1DB954")
                cat_list_str = seg_categories.get(seg_label, "No spend recorded")

                st.markdown(
                    f"""
                    <div style="
                        background-color: #181818;
                        border: 1px solid #2A2A2A;
                        border-radius: 10px;
                        padding: 10px 14px;
                        margin-top: 8px;
                        display: flex;
                        align-items: center;
                        gap: 12px;
                    ">
                        <div style="
                            min-width: 62px;
                            text-align: center;
                            border-left: 4px solid {dot_color};
                            padding-left: 8px;
                        ">
                            <div style="color: #F5F5F5; font-size: 1.25rem; font-weight: 800; line-height: 1.1;">
                                {pct_val:.0f}%
                            </div>
                            <div style="color: #A3A3A3; font-size: 0.75rem; margin-top: 2px;">
                                S${amt_val:,.0f}
                            </div>
                        </div>
                        <div>
                            <div style="color: #F5F5F5; font-size: 0.9rem; font-weight: 700; margin-bottom: 2px;">
                                {seg_label}
                            </div>
                            <div style="color: #A3A3A3; font-size: 0.78rem; line-height: 1.3;">
                                {cat_list_str}
                            </div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        with r1_right:
            # 1. Monthly Expenses vs. Budget Limit Bar Chart
            if fig_mo_exp is not None:
                fig_mo_exp.update_layout(height=360)
                mo_event = st.plotly_chart(
                    fig_mo_exp,
                    use_container_width=True,
                    config={"displayModeBar": False},
                    on_select="rerun",
                    selection_mode="points",
                    key="mo_exp_chart",
                )
                clicked_months = (
                    [pt["x"] for pt in mo_event.selection.points]
                    if mo_event and mo_event.selection.points
                    else []
                )
                new_mo = clicked_months[0] if clicked_months else None
                if new_mo != st.session_state["exp_sel_month"]:
                    st.session_state["exp_sel_month"] = new_mo
                    st.rerun()

            # 2. Monthly Avg Spend by Category (Vertical Bars + Green Last-Year Benchmark Lines) + YoY Metrics Below
            if sel_mo:
                cat_base_df = curr_yr_all[curr_yr_all["month_year"].dt.strftime("%b %Y") == sel_mo].copy()
                cat_divisor = 1
            else:
                # Include current month (<= current_month_start) so Jan 2027 shows up
                cat_base_df = curr_yr_all[curr_yr_all["month_year"] <= current_month_start].copy()
                cat_divisor = max(cat_base_df["month_year"].nunique(), 1)

            cat_summary = (
                cat_base_df.groupby("Category", as_index=False)["Amount"]
                .sum()
                .assign(Avg_Amount=lambda d: d["Amount"] / cat_divisor)
                .sort_values("Avg_Amount", ascending=False)
                .reset_index(drop=True)
            )
            cat_summary = cat_summary[cat_summary["Avg_Amount"] > 0].reset_index(drop=True)

            yoy_lookup = {}
            if prev_months_count > 0:
                curr_all_completed = expense_df[
                    (expense_df["Year"] == selected_exp_year) & (expense_df["month_year"] <= current_month_start)
                ]
                prev_all_completed = expense_df[
                    (expense_df["Year"] == (selected_exp_year - 1)) & (expense_df["month_year"] < current_month_start)
                ]
                c_mo_n = max(curr_all_completed["month_year"].nunique(), 1)
                p_mo_n = max(prev_all_completed["month_year"].nunique(), 1)

                curr_cat_avg = (
                    curr_all_completed.groupby("Category", as_index=False)["Amount"]
                    .sum()
                    .assign(Curr_Avg=lambda d: d["Amount"] / c_mo_n)[["Category", "Curr_Avg"]]
                )
                prev_cat_avg = (
                    prev_all_completed.groupby("Category", as_index=False)["Amount"]
                    .sum()
                    .assign(Prev_Avg=lambda d: d["Amount"] / p_mo_n)[["Category", "Prev_Avg"]]
                )
                cat_yoy = pd.merge(curr_cat_avg, prev_cat_avg, on="Category", how="outer").fillna(0.0)
                for _, r in cat_yoy.iterrows():
                    cat_name = r["Category"]
                    c_avg, p_avg = r["Curr_Avg"], r["Prev_Avg"]
                    if p_avg > 0:
                        pct = (c_avg - p_avg) / p_avg * 100
                        yoy_lookup[cat_name] = (pct, f"{pct:+.0f}%", c_avg, p_avg)
                    elif c_avg > 0:
                        yoy_lookup[cat_name] = (100.0, "New", c_avg, 0.0)

            def get_yoy_style(pct_val, label_str):
                if label_str == "New":
                    return "#FB7185", "rgba(244, 63, 94, 0.22)"
                intensity = min(abs(pct_val) / 100.0, 1.0)
                if pct_val > 0:
                    alpha = 0.12 + 0.33 * intensity
                    text_hex = "#FF4D6D" if intensity > 0.5 else "#FB7185"
                    return text_hex, f"rgba(244, 63, 94, {alpha:.2f})"
                elif pct_val < 0:
                    alpha = 0.12 + 0.33 * intensity
                    text_hex = "#1ED760" if intensity > 0.5 else "#4ADE80"
                    return text_hex, f"rgba(29, 185, 84, {alpha:.2f})"
                return "#A3A3A3", "rgba(163, 163, 163, 0.12)"

            with st.container():
                bar_colors = []
                for i, c_row in cat_summary.iterrows():
                    if sel_cat:
                        bar_colors.append("#FB7185" if c_row["Category"] == sel_cat else "#2A2A2A")
                    else:
                        bar_colors.append("#FB7185" if i < 3 else "#333333")

                cat_summary["Prev_Avg"] = [
                    yoy_lookup.get(c_name, (0.0, "0%", 0.0, 0.0))[3]
                    for c_name in cat_summary["Category"]
                ]

                fig_cat = go.Figure()
                fig_cat.add_trace(
                    go.Bar(
                        x=cat_summary["Category"],
                        y=cat_summary["Avg_Amount"],
                        name=f"{selected_exp_year} Avg/Mo",
                        marker_color=bar_colors,
                        text=cat_summary["Avg_Amount"].apply(lambda v: f"S${v:,.0f}"),
                        textposition="outside",
                        cliponaxis=False,
                        textfont=dict(color="#F5F5F5", size=15),
                        customdata=cat_summary["Prev_Avg"],
                        hovertemplate=(
                            "%{x}<br>"
                            f"{selected_exp_year} Avg/Mo: S$%{{y:,.0f}}<br>"
                            f"{selected_exp_year - 1} Avg/Mo: S$%{{customdata:,.0f}}<extra></extra>"
                        ),
                    )
                )

                # Horizontal green benchmark line across each vertical bar for last year's monthly average
                if prev_months_count > 0:
                    shapes = []
                    for idx, r in cat_summary.iterrows():
                        p_val = r["Prev_Avg"]
                        if p_val > 0:
                            shapes.append(
                                dict(
                                    type="line",
                                    xref="x",
                                    yref="y",
                                    x0=idx - 0.36,
                                    x1=idx + 0.36,
                                    y0=p_val,
                                    y1=p_val,
                                    line=dict(color="#4ADE80", width=3),
                                )
                            )
                    fig_cat.update_layout(shapes=shapes)
                    fig_cat.add_trace(
                        go.Scatter(
                            x=[None],
                            y=[None],
                            mode="lines",
                            line=dict(color="#4ADE80", width=3),
                            name=f"{selected_exp_year - 1} Monthly Avg",
                        )
                    )

                fig_cat = style_fig(fig_cat, height=340)
                max_bar_y = cat_summary["Avg_Amount"].max() if not cat_summary.empty else 100
                max_prev_y = cat_summary["Prev_Avg"].max() if not cat_summary.empty else 0
                max_cat_y = max(max_bar_y, max_prev_y, 100)

                cat_title_scope = sel_mo if sel_mo else f"{selected_exp_year} • {cat_divisor} Mos"
                fig_cat.update_layout(
                    title=f"Monthly Avg Spend by Category ({cat_title_scope})",
                    xaxis_title="",
                    yaxis_title="Monthly Avg Spend (SGD)",
                    showlegend=(prev_months_count > 0),
                    legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0),
                    margin=dict(t=65, b=65, l=15, r=15),
                    xaxis=dict(tickangle=-35, automargin=True, tickfont=dict(size=12)),
                    yaxis=dict(tickprefix="S$", tickformat=",.0f", range=[0, max_cat_y * 1.24]),
                )

                cat_event = st.plotly_chart(
                    fig_cat,
                    use_container_width=True,
                    config={"displayModeBar": False},
                    on_select="rerun",
                    selection_mode="points",
                    key="cat_exp_chart",
                )
                clicked_cats = (
                    [pt["x"] for pt in cat_event.selection.points]
                    if cat_event and cat_event.selection.points
                    else []
                )
                new_cat = clicked_cats[0] if clicked_cats else None
                if new_cat != st.session_state["exp_sel_cat"]:
                    st.session_state["exp_sel_cat"] = new_cat
                    st.rerun()

                # Compact 4-Per-Row YoY % Change Cards (Higher Spend First, Then Lower Spend)
                if prev_months_count > 0 and yoy_lookup:
                    st.markdown(
                        f"<div style='color:#A3A3A3; font-size:0.88rem; font-weight:600; margin: 10px 0 8px 2px;'>"
                        f"Monthly Avg Spend % Change vs. {selected_exp_year - 1}"
                        f"</div>",
                        unsafe_allow_html=True,
                    )

                    pos_items = []
                    neg_items = []
                    for c_name, (pct_val, label_str, c_avg, p_avg) in yoy_lookup.items():
                        if c_avg == 0 and p_avg == 0:
                            continue
                        item = (c_name, pct_val, label_str, c_avg, p_avg)
                        if pct_val > 0 or label_str == "New":
                            pos_items.append(item)
                        elif pct_val < 0:
                            neg_items.append(item)

                    pos_items.sort(key=lambda x: (x[2] == "New", x[1]), reverse=True)
                    neg_items.sort(key=lambda x: x[1], reverse=False)
                    all_sorted_items = pos_items + neg_items

                    cols_per_row = 3
                    for start_idx in range(0, len(all_sorted_items), cols_per_row):
                        row_slice = all_sorted_items[start_idx : start_idx + cols_per_row]
                        metric_cols = st.columns(cols_per_row)
                        for col_idx, (c_name, pct_val, label_str, c_avg, p_avg) in enumerate(row_slice):
                            txt_col, bg_col = get_yoy_style(pct_val, label_str)
                            arrow = "▲" if (pct_val > 0 or label_str == "New") else "▼"
                            with metric_cols[col_idx]:
                                st.markdown(
                                    f"""
                                    <div title="{selected_exp_year}: S${c_avg:,.0f}/mo vs {selected_exp_year-1}: S${p_avg:,.0f}/mo" style="
                                        background-color: #181818;
                                        border: 1px solid #2A2A2A;
                                        border-radius: 10px;
                                        padding: 10px 14px;
                                        margin-bottom: 10px;
                                        display: flex;
                                        justify-content: space-between;
                                        align-items: center;
                                        gap: 8px;
                                    ">
                                        <div style="overflow: hidden;">
                                            <div style="color: #F5F5F5; font-size: 0.95rem; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">
                                                {c_name}
                                            </div>
                                            <div style="color: #A3A3A3; font-size: 0.82rem; margin-top: 2px;">
                                                S${c_avg:,.0f}/mo
                                            </div>
                                        </div>
                                        <div style="
                                            background-color: {bg_col};
                                            color: {txt_col};
                                            border-radius: 6px;
                                            padding: 4px 9px;
                                            font-size: 0.86rem;
                                            font-weight: 700;
                                            white-space: nowrap;
                                        ">
                                            {arrow} {label_str}
                                        </div>
                                    </div>
                                    """,
                                    unsafe_allow_html=True,
                                )

                else:
                    st.info(f"No {selected_exp_year - 1} expense data available to calculate category % change.")

elif active_page == "📈  Investment":
    st.markdown(
        """
        <div style="padding-top: 4px; padding-bottom: 12px;">
            <div style="color: #F5F5F5; font-size: 2.6rem; font-weight: 800; line-height: 1.15;">
                Investment
        </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not inv_summary_df.empty:
        current_month_start = pd.Timestamp.today().to_period("M").to_timestamp()
        inv_completed = inv_summary_df[inv_summary_df["month_year"] < current_month_start].copy()
        if inv_completed.empty:
            inv_completed = inv_summary_df.copy()

        latest_inv_date = inv_completed["month_year"].max()
        latest_inv_label = latest_inv_date.strftime("%b %Y")
        latest_inv_year = latest_inv_date.year

        # YTD baseline (Dec of previous year, or earliest month in current year)
        prev_dec_inv = inv_completed[
            (inv_completed["month_year"].dt.year == latest_inv_year - 1)
            & (inv_completed["month_year"].dt.month == 12)
        ]
        same_yr_inv = inv_completed[inv_completed["month_year"].dt.year == latest_inv_year]
        if not prev_dec_inv.empty:
            base_inv_date = prev_dec_inv["month_year"].max()
        else:
            base_inv_date = same_yr_inv["month_year"].min()
        base_inv_label = base_inv_date.strftime("%b %Y")

        # Current month broker balances & cash
        curr_broker_df = (
            inv_completed[inv_completed["month_year"] == latest_inv_date]
            .groupby("Brokers", as_index=False)[["ending_total_assets", "ending_cash_balance"]]
            .sum()
            .sort_values("ending_total_assets", ascending=False)
            .reset_index(drop=True)
        )

        # Baseline ending assets per broker
        base_broker_map = (
            inv_completed[inv_completed["month_year"] == base_inv_date]
            .groupby("Brokers")["ending_total_assets"]
            .sum()
            .to_dict()
        )

        # YTD net capital flows (Deposits - Withdrawals) strictly AFTER base_inv_date up to latest_inv_date
        ytd_flows_df = inv_completed[
            (inv_completed["month_year"] > base_inv_date)
            & (inv_completed["month_year"] <= latest_inv_date)
        ].copy()
        ytd_flows_df["Net_Flow"] = ytd_flows_df["Deposit(SGD)"] - ytd_flows_df["Withdraw(SGD)"]
        ytd_flow_map = ytd_flows_df.groupby("Brokers")["Net_Flow"].sum().to_dict()

        # Overall totals, total net cash, & true YTD P&L
        total_inv_curr = curr_broker_df["ending_total_assets"].sum()
        total_cash_curr = curr_broker_df["ending_cash_balance"].sum()
        total_inv_base = sum(base_broker_map.values())
        total_net_flow = sum(ytd_flow_map.values())

        overall_pl = (total_inv_curr - total_inv_base) - total_net_flow
        invested_basis = total_inv_base + total_net_flow
        overall_pl_pct = (overall_pl / invested_basis * 100) if invested_basis > 0 else 0.0

        if overall_pl >= 0:
            inv_badge_col = "#4ADE80"
            inv_badge_bg = "rgba(29, 185, 84, 0.14)"
            inv_arrow = "▲"
            inv_badge_txt = f"+S${overall_pl:,.0f} ({overall_pl_pct:+.1f}% YTD P&L vs {base_inv_label})"
        else:
            inv_badge_col = "#FB7185"
            inv_badge_bg = "rgba(244, 63, 94, 0.14)"
            inv_arrow = "▼"
            inv_badge_txt = f"-S${abs(overall_pl):,.0f} ({overall_pl_pct:+.1f}% YTD P&L vs {base_inv_label})"

        tot_cash_str = (
            f"S${total_cash_curr:,.0f}"
            if total_cash_curr >= 0
            else f"-S${abs(total_cash_curr):,.0f}"
        )
        tot_cash_col = "#A3A3A3" if total_cash_curr >= 0 else "#FB7185"

        num_brokers = len(curr_broker_df)
        kpi_cols = st.columns([1.45] + [1.0] * max(num_brokers, 1))

        # Left: Borderless Overall Investment Hero Metric (with Total Cash line & True YTD P&L)
        with kpi_cols[0]:
            st.markdown(
                f"""
                    <div style="color: #F5F5F5; font-size: 3.0rem; font-weight: 800; line-height: 1.1; margin-bottom: 6px;">
                        S${total_inv_curr:,.0f}
                    </div>
                    <div style="color: {tot_cash_col}; font-size: 0.85rem; font-weight: 600; margin-bottom: 10px;">
                        Net Broker Cash: {tot_cash_str}
                    </div>
                    <div style="
                        display: inline-block;
                        background-color: {inv_badge_bg};
                        color: {inv_badge_col};
                        border-radius: 6px;
                        padding: 4px 10px;
                        font-size: 0.83rem;
                        font-weight: 600;
                    ">
                        {inv_arrow} {inv_badge_txt}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        # Right: Individual Broker Cards (Assets, Cash Balance, & True YTD P&L)
        for idx, b_row in curr_broker_df.iterrows():
            b_raw_name = b_row["Brokers"]
            b_name = str(b_raw_name).strip()
            b_val = b_row["ending_total_assets"]
            b_cash = b_row["ending_cash_balance"]
            b_share = (b_val / total_inv_curr * 100) if total_inv_curr > 0 else 0.0

            b_base = base_broker_map.get(b_raw_name, 0.0)
            b_flow = ytd_flow_map.get(b_raw_name, 0.0)
            b_pl = (b_val - b_base) - b_flow

            pl_col = "#4ADE80" if b_pl >= 0 else "#FB7185"
            pl_bg = "rgba(29, 185, 84, 0.14)" if b_pl >= 0 else "rgba(244, 63, 94, 0.14)"
            pl_arrow = "▲" if b_pl >= 0 else "▼"
            pl_str = f"+S${b_pl:,.0f}" if b_pl >= 0 else f"-S${abs(b_pl):,.0f}"

            cash_str = f"S${b_cash:,.0f}" if b_cash >= 0 else f"-S${abs(b_cash):,.0f}"
            cash_col = "#A3A3A3" if b_cash >= 0 else "#FB7185"

            with kpi_cols[idx + 1]:
                st.markdown(
                    f"""
                    <div style="
                        background-color: #181818;
                        border: 1px solid #2A2A2A;
                        border-radius: 12px;
                        padding: 14px 16px;
                        height: 100%;
                    ">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px;">
                            <span style="color: #A3A3A3; font-size: 0.7rem; font-weight: 400;">{b_name}</span>
                            <span style="color: #737373; font-size: 0.6rem; font-weight: 400;">{b_share:.1f}%</span>
                        </div>
                        <div style="color: #F5F5F5; font-size: 1.3rem; font-weight: 400; line-height: 1.15; margin-bottom: 6px;">
                            S${b_val:,.0f}
                        </div>
                        <div style="color: {cash_col}; font-size: 0.7rem; font-weight: 400; margin-bottom: 8px;">
                            Cash: {cash_str}
                        </div>
                        <div style="
                            display: inline-block;
                            background-color: {pl_bg};
                            color: {pl_col};
                            border-radius: 5px;
                            padding: 3px 8px;
                            font-size: 0.78rem;
                            font-weight: 500;
                        ">
                            {pl_arrow} {pl_str} YTD P&L
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        st.write("")
    # ==========================================
    # ROW 1: Portfolio vs. S&P 500 Line Chart (Left) | Open Positions Table (Right)
    # ==========================================
    row1_left, row1_right = st.columns([1.4, 1], gap="medium")

    with row1_left:
        if not monthly_df.empty:
            monthly_df.columns = monthly_df.columns.str.strip()
            col_map = {c.lower().replace(" ", "_"): c for c in monthly_df.columns}

            dep_col = col_map.get("deposit_sgd") or col_map.get("deposit(sgd)")
            wd_col = col_map.get("withdraw_sgd") or col_map.get("withdraw(sgd)")
            end_col = col_map.get("ending_total_assets")
            prev_col = col_map.get("previous_month_assets")

            sp_candidates = [col_map.get(k) for k in ["s_p", "s.p", "sp500", "sp500_close"] if col_map.get(k)]
            sp_price_col = next(
                (c for c in sp_candidates if pd.to_numeric(monthly_df[c], errors="coerce").notna().any()),
                None,
            )

            if all(["month_year" in monthly_df.columns, dep_col, wd_col, end_col, prev_col, sp_price_col]):
                perf_df = monthly_df.copy()
                perf_df["month_year"] = pd.to_datetime(perf_df["month_year"])
                for c in [dep_col, wd_col, end_col, prev_col, sp_price_col]:
                    perf_df[c] = pd.to_numeric(perf_df[c], errors="coerce")

                perf_df = perf_df.sort_values("month_year").reset_index(drop=True)
                perf_df[sp_price_col] = perf_df[sp_price_col].ffill().bfill()
                perf_df = perf_df.dropna(subset=[end_col, sp_price_col]).reset_index(drop=True)
                perf_df[[dep_col, wd_col, prev_col]] = perf_df[[dep_col, wd_col, prev_col]].fillna(0.0)

                if not perf_df.empty:
                    st.markdown(
                        "<div style='color:#F5F5F5; font-size:1.25rem; font-weight:700; margin-bottom: 8px;'>"
                        "My Portfolio Return (%) vs. S&P 500 Price"
                        "</div>",
                        unsafe_allow_html=True,
                    )

                    net_flow = perf_df[dep_col] - perf_df[wd_col]
                    monthly_pl = perf_df[end_col] - perf_df[prev_col] - net_flow

                    capital_base = perf_df.apply(
                        lambda r: (r[dep_col] - r[wd_col])
                        if r[prev_col] == 0
                        else (r[prev_col] + 0.5 * (r[dep_col] - r[wd_col])),
                        axis=1,
                    )
                    perf_df["calc_monthly_ret"] = (monthly_pl / capital_base.replace(0, pd.NA)).fillna(0.0)

                    cum_growth = (1 + perf_df["calc_monthly_ret"]).cumprod()
                    perf_df["Portfolio_Cum_Ret"] = (cum_growth / cum_growth.iloc[0] - 1) * 100

                    p_min, p_max = perf_df["Portfolio_Cum_Ret"].min(), perf_df["Portfolio_Cum_Ret"].max()
                    p_pad = max((p_max - p_min) * 0.1, 5.0)
                    y1_min, y1_max = p_min - p_pad, p_max + p_pad

                    sp_start = perf_df[sp_price_col].iloc[0]
                    y2_min = sp_start * (1 + y1_min / 100.0)
                    y2_max = sp_start * (1 + y1_max / 100.0)

                    fig_bench = make_subplots(specs=[[{"secondary_y": True}]])

                    fig_bench.add_trace(
                        go.Scatter(
                            x=perf_df["month_year"],
                            y=perf_df["Portfolio_Cum_Ret"],
                            mode="lines+markers",
                            name="My Portfolio Return (%)",
                            line=dict(color="#1DB954", width=3),
                            hovertemplate="%{y:+.2f}%<extra>My Portfolio</extra>",
                        ),
                        secondary_y=False,
                    )

                    fig_bench.add_trace(
                        go.Scatter(
                            x=perf_df["month_year"],
                            y=perf_df[sp_price_col],
                            mode="lines+markers",
                            name="S&P 500 Price",
                            line=dict(color="#60A5FA", width=2.5, dash="dot"),
                            marker=dict(size=5),
                            hovertemplate="$%{y:,.2f}<extra>S&P 500</extra>",
                        ),
                        secondary_y=True,
                    )

                    fig_bench.add_hline(y=0, line_width=1, line_dash="solid", line_color="rgba(255,255,255,0.2)", secondary_y=False)
                    fig_bench = style_fig(fig_bench, height=310)

                    fig_bench.update_yaxes(
                        title_text="Portfolio Return (%)",
                        ticksuffix="%",
                        range=[y1_min, y1_max],
                        secondary_y=False,
                    )
                    fig_bench.update_yaxes(
                        title_text="S&P 500 Price",
                        tickprefix="$",
                        tickformat=",.0f",
                        range=[y2_min, y2_max],
                        showgrid=False,
                        secondary_y=True,
                    )
                    fig_bench.update_layout(
                        hovermode="x unified",
                        margin=dict(t=20, b=10, l=10, r=10),
                        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
                    )

                    st.plotly_chart(fig_bench, use_container_width=True, config={"displayModeBar": False})

    with row1_right:
        if not brokers_df.empty and "unrealized_p_l" in brokers_df.columns:
            st.markdown(
                "<div style='color:#F5F5F5; font-size:1.25rem; font-weight:700; margin-bottom: 8px;'>"
                "Open Positions (Unrealized P&L)"
                "</div>",
                unsafe_allow_html=True,
            )

            open_df = brokers_df.copy()
            open_df["unrealized_p_l"] = pd.to_numeric(open_df["unrealized_p_l"], errors="coerce").fillna(0.0)
            open_df = open_df[open_df["unrealized_p_l"].abs() > 1e-6].copy()

            # Remove rows where stock ticker is missing/NAN
            open_df["stock_clean"] = open_df["stock"].fillna("").astype(str).str.strip().str.upper()
            open_df = open_df[~open_df["stock_clean"].isin(["", "NAN", "NONE", "NULL"])].copy()

            if not open_df.empty:
                def format_contract(row):
                    ticker = row["stock_clean"]
                    sec_type = str(row.get("security_type", "")).strip().upper()
                    if sec_type == "OPT":
                        exp = str(row.get("expiration_date", "")).strip()
                        opt = str(row.get("option_type", "")).strip().upper()
                        strike = row.get("strike_price", "")
                        strike_str = f"${float(strike):g}" if pd.notna(strike) and str(strike).strip() != "" else ""
                        return f"{ticker} {exp} {strike_str} {opt}".strip()
                    return ticker

                open_df["Position"] = open_df.apply(format_contract, axis=1)

                for num_c in ["order_qty", "average_price", "live_price"]:
                    if num_c in open_df.columns:
                        open_df[num_c] = pd.to_numeric(open_df[num_c], errors="coerce")

                open_df = open_df.sort_values("unrealized_p_l", ascending=False).reset_index(drop=True)

                tot_unrealized = open_df["unrealized_p_l"].sum()
                tot_color = "#1DB954" if tot_unrealized >= 0 else "#FB7185"
                tot_str = f"+${tot_unrealized:,.2f}" if tot_unrealized >= 0 else f"-${abs(tot_unrealized):,.2f}"

                # Build HTML rows inside the same dark card container
                rows_html = []
                for _, r in open_df.iterrows():
                    broker = str(r.get("Brokers", "-")).strip()
                    pos = r["Position"]
                    qty = f"{r['order_qty']:,.0f}" if pd.notna(r.get("order_qty")) else "-"
                    avg = f"${r['average_price']:,.2f}" if pd.notna(r.get("average_price")) else "-"
                    live = f"${r['live_price']:,.2f}" if pd.notna(r.get("live_price")) else "-"
                    pl_val = r["unrealized_p_l"]
                    pl_color = "#1DB954" if pl_val >= 0 else "#FB7185"
                    pl_str = f"+${pl_val:,.2f}" if pl_val >= 0 else f"-${abs(pl_val):,.2f}"

                    rows_html.append(
                        f"<tr style='border-bottom: 1px solid rgba(255,255,255,0.06);'>"
                        f"<td style='padding: 5px 6px; color: #E5E5E5;'>{broker}</td>"
                        f"<td style='padding: 5px 6px; color: #F5F5F5; font-weight: 600;'>{pos}</td>"
                        f"<td style='padding: 5px 6px; color: #A3A3A3; text-align: right;'>{qty}</td>"
                        f"<td style='padding: 5px 6px; color: #A3A3A3; text-align: right;'>{avg}</td>"
                        f"<td style='padding: 5px 6px; color: #A3A3A3; text-align: right;'>{live}</td>"
                        f"<td style='padding: 5px 6px; color: {pl_color}; font-weight: 600; text-align: right; white-space: nowrap;'>{pl_str}</td>"
                        f"</tr>"
                    )

                card_html = (
                    f"<div style='background-color: #181818; border-radius: 12px; padding: 12px 16px; height: 310px; max-height: 310px; box-sizing: border-box; overflow: hidden; display: flex; flex-direction: column;'>"
                    f"  <div style='margin-bottom: 6px; padding-bottom: 6px; border-bottom: 1px solid rgba(255,255,255,0.08); flex-shrink: 0;'>"
                    f"    <div style='color: #A3A3A3; font-size: 0.78rem; margin-bottom: 1px;'>Total Unrealized P&L</div>"
                    f"    <div style='color: {tot_color}; font-size: 1.65rem; font-weight: 700; line-height: 1.1;'>{tot_str}</div>"
                    f"  </div>"
                    f"  <div style='overflow-y: auto; flex: 1; min-height: 0;'>"
                    f"    <table style='width: 100%; border-collapse: collapse; font-size: 0.8rem;'>"
                    f"      <thead>"
                    f"        <tr style='color: #8E8E8E; font-size: 0.74rem; text-align: left; border-bottom: 1px solid rgba(255,255,255,0.1);'>"
                    f"          <th style='padding: 4px 6px;'>Broker</th>"
                    f"          <th style='padding: 4px 6px;'>Position</th>"
                    f"          <th style='padding: 4px 6px; text-align: right;'>Qty</th>"
                    f"          <th style='padding: 4px 6px; text-align: right;'>Avg</th>"
                    f"          <th style='padding: 4px 6px; text-align: right;'>Live</th>"
                    f"          <th style='padding: 4px 6px; text-align: right;'>Unrealized P&L</th>"
                    f"        </tr>"
                    f"      </thead>"
                    f"      <tbody>{''.join(rows_html)}</tbody>"
                    f"    </table>"
                    f"  </div>"
                    f"</div>"
                )

                st.markdown(card_html, unsafe_allow_html=True)
            else:
                st.info("No open positions with non-zero unrealized P&L found.")

    # ==========================================
    # ROW 2: Security Type Metrics + Full-Width Stock P&L Treemap
    # ==========================================
    if not brokers_df.empty and {"stock", "pl"}.issubset(brokers_df.columns):
        st_df = brokers_df.copy()
        st_df["stock"] = st_df["stock"].astype(str).str.strip().str.upper()
        st_df["stock_type"] = (
            st_df["stock_type"]
            .fillna("Other")
            .astype(str)
            .str.strip()
            .replace({"": "Other", "nan": "Other"})
            if "stock_type" in st_df.columns
            else "All"
        )
        st_df["security_type"] = (
            st_df["security_type"]
            .fillna("Other")
            .astype(str)
            .str.strip()
            .replace({"": "Other", "nan": "Other"})
            .str.upper()
            if "security_type" in st_df.columns
            else "ALL"
        )
        st_df["Brokers"] = (
            st_df["Brokers"].fillna("Unknown").astype(str).str.strip()
            if "Brokers" in st_df.columns
            else "All"
        )
        st_df["pl"] = pd.to_numeric(st_df["pl"], errors="coerce").fillna(0.0)

        # Header + Broker Filter + Security Type Filter
        tm_head_col, tm_broker_col, tm_sec_col = st.columns([2.2, 1, 1], gap="medium")
        with tm_head_col:
            st.markdown(
                "<div style='color:#F5F5F5; font-size:1.25rem; font-weight:700; margin-top: 22px;'>"
                "Total P&L by Stock & Security Type"
                "</div>",
                unsafe_allow_html=True,
            )
        with tm_broker_col:
            broker_opts = ["All Brokers"] + sorted(st_df["Brokers"].unique().tolist())
            sel_tm_broker = st.selectbox("Broker Filter", options=broker_opts, index=0, key="tm_broker_select")

        if sel_tm_broker != "All Brokers":
            st_df = st_df[st_df["Brokers"] == sel_tm_broker]

        with tm_sec_col:
            sec_opts = ["All Security Types"] + sorted(st_df["security_type"].unique().tolist())
            sel_tm_sec = st.selectbox("Security Type Filter", options=sec_opts, index=0, key="tm_sec_select")

        # --- Security Type Metric Cards Above Treemap (reflects selected Broker) ---
        sec_type_df = (
            st_df.groupby("security_type", as_index=False)["pl"]
            .sum()
            .rename(columns={"pl": "Type_PL"})
        )
        sec_type_df = sec_type_df[sec_type_df["Type_PL"] != 0].sort_values("Type_PL", ascending=False).reset_index(drop=True)

        if not sec_type_df.empty:
            metric_cols = st.columns(len(sec_type_df))
            for idx, row in sec_type_df.iterrows():
                sec_name = row["security_type"]
                val = row["Type_PL"]
                val_color = "#1DB954" if val >= 0 else "#FB7185"
                val_str = f"+${val:,.2f}" if val >= 0 else f"-${abs(val):,.2f}"

                with metric_cols[idx]:
                    st.markdown(
                        f"<div style='background-color: #181818; border-radius: 10px; padding: 12px 16px; margin-bottom: 12px;'>"
                        f"  <div style='color: #A3A3A3; font-size: 0.82rem; margin-bottom: 2px;'>{sec_name} P&L</div>"
                        f"  <div style='color: {val_color}; font-size: 1.55rem; font-weight: 700;'>{val_str}</div>"
                        f"</div>",
                        unsafe_allow_html=True,
                    )

        # Apply Security Type Filter to the Treemap
        if sel_tm_sec != "All Security Types":
            st_df = st_df[st_df["security_type"] == sel_tm_sec]

        # --- Full-Width Stock P&L Treemap ---
        stock_pl_df = st_df.groupby(["stock_type", "stock"], as_index=False)["pl"].sum()
        stock_pl_df = stock_pl_df[stock_pl_df["pl"] != 0].copy()

        if not stock_pl_df.empty:
            def fmt_pl(v):
                return f"+${v:,.0f}" if v > 0 else f"-${abs(v):,.0f}"

            sector_totals = stock_pl_df.groupby("stock_type")["pl"].transform("sum")
            stock_pl_df["Sector_Label"] = [
                f"{sec} ({fmt_pl(tot)})"
                for sec, tot in zip(stock_pl_df["stock_type"], sector_totals)
            ]

            stock_pl_df["Abs_PL"] = stock_pl_df["pl"].abs()
            stock_pl_df["PL_Label"] = stock_pl_df["pl"].apply(fmt_pl)
            stock_pl_df["Status"] = stock_pl_df["pl"].apply(lambda v: "Profit" if v > 0 else "Loss")

            max_abs = stock_pl_df["Abs_PL"].max()

            fig_treemap = px.treemap(
                stock_pl_df,
                path=["Sector_Label", "stock"],
                values="Abs_PL",
                color="pl",
                color_continuous_scale=[
                    [0.0, "#E11D48"],
                    [0.45, "#FB7185"],
                    [0.5, "#262626"],
                    [0.55, "#4ADE80"],
                    [1.0, "#1DB954"],
                ],
                range_color=[-max_abs, max_abs],
                custom_data=["PL_Label", "Status", "Sector_Label"],
            )

            fig_treemap = style_fig(fig_treemap, height=450)

            fig_treemap.update_traces(
                texttemplate="<b>%{label}</b><br>%{customdata[0]}",
                textposition="middle center",
                textfont=dict(color="#F5F5F5", size=13, family="sans-serif"),
                marker=dict(
                    line=dict(color="#121212", width=2),
                    pad=dict(t=24, l=3, r=3, b=3),
                ),
                pathbar=dict(visible=False),
                root_color="rgba(0,0,0,0)",
                hovertemplate=(
                    "<b>%{label}</b><br>"
                    "Total P&L: %{customdata[0]} (%{customdata[1]})<extra></extra>"
                ),
            )

            fig_treemap.update_layout(
                margin=dict(t=0, b=0, l=0, r=0),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                coloraxis_showscale=False,
            )

            st.plotly_chart(fig_treemap, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("No non-zero stock P&L records found for the selected filters.")

     # ==========================================
    # Option Transactions Table (Left) | Monthly Cumulative OPT + P/C Pie (Right)
    # ==========================================
    if not brokers_df.empty and {"security_type", "pl"}.issubset(brokers_df.columns):
        opt_df = brokers_df.copy()
        opt_df["sec_clean"] = opt_df["security_type"].fillna("").astype(str).str.strip().str.upper()
        opt_df = opt_df[opt_df["sec_clean"] == "OPT"].copy()

        if not opt_df.empty:
            opt_df["stock_clean"] = opt_df["stock"].fillna("-").astype(str).str.strip().str.upper()
            opt_df["opt_type_clean"] = opt_df["option_type"].fillna("-").astype(str).str.strip().str.upper()
            opt_df["strike_num"] = pd.to_numeric(opt_df["strike_price"], errors="coerce")
            opt_df["pl_num"] = pd.to_numeric(opt_df["pl"], errors="coerce").fillna(0.0)

            # Parse expiration_date (e.g., "24 Dec 26") for sorting latest first
            opt_df["exp_str"] = opt_df["expiration_date"].fillna("").astype(str).str.strip()
            opt_df["exp_dt"] = pd.to_datetime(opt_df["exp_str"], format="%d %b %y", errors="coerce")
            mask_exp_na = opt_df["exp_dt"].isna() & (opt_df["exp_str"] != "")
            if mask_exp_na.any():
                opt_df.loc[mask_exp_na, "exp_dt"] = pd.to_datetime(opt_df.loc[mask_exp_na, "exp_str"], errors="coerce")

            # Parse fill_time strictly (ignore blank fill_time summary rows)
            fill_raw = (
                opt_df["fill_time"].fillna("").astype(str).str.strip()
                if "fill_time" in opt_df.columns
                else pd.Series("", index=opt_df.index)
            )
            opt_df["fill_dt"] = pd.to_datetime(fill_raw, format="%d %b %y", errors="coerce")
            mask_f_na = opt_df["fill_dt"].isna() & (fill_raw != "")
            if mask_f_na.any():
                opt_df.loc[mask_f_na, "fill_dt"] = pd.to_datetime(fill_raw.loc[mask_f_na], errors="coerce")

            # Keep only actual option trades with valid Put/Call and Expiration Date
            opt_mo_df = opt_df[
                opt_df["exp_dt"].notna() & opt_df["opt_type_clean"].isin(["P", "C"])
            ].copy()

            # Sort table by latest expiration date first
            opt_df = opt_df.sort_values(["exp_dt", "stock_clean"], ascending=[False, True]).reset_index(drop=True)

            opt_left, opt_right = st.columns([1.05, 1.15], gap="medium")

            # --- LEFT: Borderless Option Transactions Table ---
            with opt_left:
                st.markdown(
                    "<div style='color:#F5F5F5; font-size:1.25rem; font-weight:700; margin-top: 22px; margin-bottom: 8px;'>"
                    "Option Transactions (Latest First)"
                    "</div>",
                    unsafe_allow_html=True,
                )

                rows_html = []
                for _, r in opt_df.iterrows():
                    exp_disp = r["exp_str"] if r["exp_str"] else "-"
                    stk_disp = r["stock_clean"]
                    otype_disp = r["opt_type_clean"]
                    otype_badge_bg = "rgba(29, 185, 84, 0.16)" if otype_disp == "C" else "rgba(251, 113, 133, 0.16)"
                    otype_badge_col = "#4ADE80" if otype_disp == "C" else "#FB7185"

                    strike_disp = f"${r['strike_num']:,.2f}".rstrip("0").rstrip(".") if pd.notna(r["strike_num"]) else "-"
                    pl_v = r["pl_num"]
                    pl_col = "#1DB954" if pl_v > 0 else ("#FB7185" if pl_v < 0 else "#A3A3A3")
                    pl_disp = f"+${pl_v:,.2f}" if pl_v > 0 else (f"-${abs(pl_v):,.2f}" if pl_v < 0 else "$0.00")

                    rows_html.append(
                        f"<tr>"
                        f"<td style='padding: 7px 8px; color: #D4D4D4; white-space: nowrap;'>{exp_disp}</td>"
                        f"<td style='padding: 7px 8px; color: #F5F5F5; font-weight: 700;'>{stk_disp}</td>"
                        f"<td style='padding: 7px 8px; text-align: center;'>"
                        f"  <span style='background:{otype_badge_bg}; color:{otype_badge_col}; padding: 2px 8px; border-radius: 5px; font-weight: 700; font-size: 0.78rem;'>{otype_disp}</span>"
                        f"</td>"
                        f"<td style='padding: 7px 8px; color: #D4D4D4; text-align: right;'>{strike_disp}</td>"
                        f"<td style='padding: 7px 8px; color: {pl_col}; font-weight: 600; text-align: right; white-space: nowrap;'>{pl_disp}</td>"
                        f"</tr>"
                    )

                no_line_table_html = (
                    f"<div style='background-color: #181818; border-radius: 12px; padding: 14px 16px; height: 615px; max-height: 615px; box-sizing: border-box; overflow: hidden; display: flex; flex-direction: column;'>"
                    f"  <div style='overflow-y: auto; flex: 1; min-height: 0;'>"
                    f"    <table style='width: 100%; border-collapse: collapse; border: none; font-size: 0.85rem;'>"
                    f"      <thead>"
                    f"        <tr style='color: #8E8E8E; font-size: 0.78rem; text-align: left;'>"
                    f"          <th style='padding: 6px 8px; border: none;'>Expiration Date</th>"
                    f"          <th style='padding: 6px 8px; border: none;'>Stock</th>"
                    f"          <th style='padding: 6px 8px; border: none; text-align: center;'>Option Type</th>"
                    f"          <th style='padding: 6px 8px; border: none; text-align: right;'>Strike Price</th>"
                    f"          <th style='padding: 6px 8px; border: none; text-align: right;'>P&L ($)</th>"
                    f"        </tr>"
                    f"      </thead>"
                    f"      <tbody>{''.join(rows_html)}</tbody>"
                    f"    </table>"
                    f"  </div>"
                    f"</div>"
                )
                st.markdown(no_line_table_html, unsafe_allow_html=True)

            # --- RIGHT: Cumulative Option P&L + Put/Call Pie Chart ---
            with opt_right:
                tot_opt_pl = opt_mo_df["pl_num"].sum()
                tot_opt_str = f"+${tot_opt_pl:,.2f}" if tot_opt_pl >= 0 else f"-${abs(tot_opt_pl):,.2f}"
                tot_opt_col = "#1DB954" if tot_opt_pl >= 0 else "#FB7185"

                st.markdown(
                    f"<div style='color:#F5F5F5; font-size:1.25rem; font-weight:700; margin-top: 22px; margin-bottom: 8px;'>"
                    f"Cumulative Option P&L (<span style='color:{tot_opt_col};'>{tot_opt_str}</span>)"
                    f"</div>",
                    unsafe_allow_html=True,
                )

                # Top Chart: Monthly Option P&L (Left Axis) + Cumulative P&L (Right Axis)
                if not opt_mo_df.empty:
                    opt_mo_df["month_year"] = opt_mo_df["exp_dt"].dt.to_period("M").dt.to_timestamp()
                    # Keep historical months up to the current month (excludes future Sep 2027 open contract)
                    opt_mo_df = opt_mo_df[opt_mo_df["month_year"] <= current_month_start]

                    monthly_opt = (
                        opt_mo_df.groupby("month_year", as_index=False)["pl_num"]
                        .sum()
                        .rename(columns={"pl_num": "Monthly_PL"})
                        .sort_values("month_year")
                        .reset_index(drop=True)
                    )
                    monthly_opt["Cum_PL"] = monthly_opt["Monthly_PL"].cumsum()
                    monthly_opt["Bar_Color"] = monthly_opt["Monthly_PL"].apply(
                        lambda v: "rgba(29, 185, 84, 0.65)" if v >= 0 else "rgba(225, 29, 72, 0.75)"
                    )

                    fig_opt_mo = make_subplots(specs=[[{"secondary_y": True}]])

                    # Left Axis: Monthly Option P&L Bars
                    fig_opt_mo.add_trace(
                        go.Bar(
                            x=monthly_opt["month_year"],
                            y=monthly_opt["Monthly_PL"],
                            name="Monthly P&L",
                            marker_color=monthly_opt["Bar_Color"],
                            hovertemplate="%{x|%b %Y}<br>Monthly P&L: $%{y:+,.2f}<extra></extra>",
                        ),
                        secondary_y=False,
                    )

                    # Right Axis: Cumulative Option P&L Line
                    fig_opt_mo.add_trace(
                        go.Scatter(
                            x=monthly_opt["month_year"],
                            y=monthly_opt["Cum_PL"],
                            mode="lines+markers",
                            name="Cumulative P&L",
                            line=dict(color="#38BDF8", width=3),
                            marker=dict(size=6, color="#7DD3FC"),
                            hovertemplate="%{x|%b %Y}<br>Cumulative P&L: $%{y:+,.2f}<extra></extra>",
                        ),
                        secondary_y=True,
                    )

                    fig_opt_mo.add_hline(y=0, line_width=1, line_color="rgba(255,255,255,0.2)", secondary_y=False)
                    fig_opt_mo = style_fig(fig_opt_mo, height=325)

                    fig_opt_mo.update_yaxes(
                        title_text="Monthly P&L ($)",
                        tickprefix="$",
                        tickformat=",.0f",
                        secondary_y=False,
                    )
                    fig_opt_mo.update_yaxes(
                        title_text="Cumulative P&L ($)",
                        tickprefix="$",
                        tickformat=",.0f",
                        showgrid=False,
                        secondary_y=True,
                    )
                    fig_opt_mo.update_layout(
                        xaxis_title="",
                        hovermode="x unified",
                        margin=dict(t=15, b=15, l=10, r=10),
                        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
                    )
                    st.plotly_chart(fig_opt_mo, use_container_width=True, config={"displayModeBar": False})


                # Bottom Chart: Put (P) vs Call (C) Distribution Pie Chart
                if not opt_mo_df.empty:
                    pc_summary = (
                        opt_mo_df.groupby("opt_type_clean", as_index=False)
                        .agg(
                            Total_PL=("pl_num", "sum"),
                            Trade_Count=("pl_num", "count"),
                        )
                    )
                    pc_summary["Abs_PL"] = pc_summary["Total_PL"].abs()
                    pc_summary = pc_summary[pc_summary["Abs_PL"] > 0].reset_index(drop=True)

                    if not pc_summary.empty:
                        label_map = {"C": "Call (C)", "P": "Put (P)"}
                        color_map = {"C": "#1DB954", "P": "#38BDF8"}

                        pc_summary["Display_Label"] = pc_summary["opt_type_clean"].map(label_map)
                        pc_summary["Slice_Color"] = pc_summary["opt_type_clean"].map(color_map)
                        pc_summary["PL_Str"] = pc_summary["Total_PL"].apply(
                            lambda v: f"+${v:,.2f}" if v >= 0 else f"-${abs(v):,.2f}"
                        )

                        fig_pc_pie = go.Figure(
                            go.Pie(
                                labels=pc_summary["Display_Label"],
                                values=pc_summary["Abs_PL"],
                                hole=0.52,
                                marker=dict(
                                    colors=pc_summary["Slice_Color"],
                                    line=dict(color="#181818", width=2),
                                ),
                                customdata=list(zip(pc_summary["PL_Str"], pc_summary["Trade_Count"])),
                                texttemplate="%{label}<br>%{customdata[0]} (%{percent})",
                                textposition="outside",
                                textfont=dict(color="#F5F5F5", size=13),
                                outsidetextfont=dict(color="#F5F5F5", size=13),
                                hovertemplate="<b>%{label}</b><br>Net P&L: %{customdata[0]} (%{percent})<br>Trades: %{customdata[1]}<extra></extra>",
                            )
                        )
                        fig_pc_pie = style_fig(fig_pc_pie, height=275)
                        fig_pc_pie.update_layout(
                            title=dict(
                                text="P&L Distribution: Put (P) vs. Call (C)",
                                font=dict(color="#F5F5F5", size=15),
                                x=0.02,
                                y=0.95,
                            ),
                            showlegend=False,
                            margin=dict(t=45, b=20, l=45, r=45),
                        )
                        st.plotly_chart(fig_pc_pie, use_container_width=True, config={"displayModeBar": False})

elif active_page == "🏦  CPF":
    if not cpf_cum_df.empty and not cpf_breakdown_df.empty:
        # 1. Prepare Cumulative CPF Data (Last 12 Months)
        cum_df = cpf_cum_df.copy()
        cum_df["month_year"] = pd.to_datetime(cum_df["month_year"])
        cum_df["Account_Type"] = cum_df["Account_Type"].astype(str).str.strip().str.upper()
        cum_df["Cumulative_Amount"] = pd.to_numeric(cum_df["Cumulative_Amount"], errors="coerce").fillna(0.0)

        valid_months = sorted(cum_df["month_year"].dropna().unique())
        last_12_months = valid_months[-12:] if len(valid_months) >= 12 else valid_months
        cum_12m = cum_df[cum_df["month_year"].isin(last_12_months)].copy()

        # Latest Total Current CPF & Individual Account Balances
        latest_month = valid_months[-1]
        latest_sub = cum_df[cum_df["month_year"] == latest_month]
        latest_oa = latest_sub[latest_sub["Account_Type"] == "OA"]["Cumulative_Amount"].sum()
        latest_sa = latest_sub[latest_sub["Account_Type"] == "SA"]["Cumulative_Amount"].sum()
        latest_ma = latest_sub[latest_sub["Account_Type"] == "MA"]["Cumulative_Amount"].sum()
        latest_cpf_total = latest_oa + latest_sa + latest_ma
        latest_month_label = pd.Timestamp(latest_month).strftime("%b %Y")

        oa_share = (latest_oa / latest_cpf_total * 100) if latest_cpf_total > 0 else 0.0
        sa_share = (latest_sa / latest_cpf_total * 100) if latest_cpf_total > 0 else 0.0
        ma_share = (latest_ma / latest_cpf_total * 100) if latest_cpf_total > 0 else 0.0

        # 12-Month Change
        base_month = valid_months[-13] if len(valid_months) >= 13 else valid_months[0]
        base_cpf_total = cum_df[cum_df["month_year"] == base_month]["Cumulative_Amount"].sum()
        base_month_label = pd.Timestamp(base_month).strftime("%b %Y")

        cpf_diff = latest_cpf_total - base_cpf_total
        cpf_pct = (cpf_diff / base_cpf_total * 100) if base_cpf_total > 0 else 0.0

        if cpf_diff >= 0:
            delta_arrow = "▲"
            delta_col = "#1DB954"
            delta_bg = "rgba(29, 185, 84, 0.15)"
            delta_str = f"+S${cpf_diff:,.2f} ({cpf_pct:+.1f}% vs {base_month_label})"
        else:
            delta_arrow = "▼"
            delta_col = "#FB7185"
            delta_bg = "rgba(251, 113, 133, 0.15)"
            delta_str = f"-S${abs(cpf_diff):,.2f} ({cpf_pct:+.1f}% vs {base_month_label})"

        # 2. Prepare Breakdown Data (summary.csv) for CON & Other Movements
        brk_df = cpf_breakdown_df.copy()
        brk_df["month_year"] = pd.to_datetime(brk_df["month_year"])
        brk_df["Code"] = brk_df["Code"].astype(str).str.strip().str.upper()
        brk_df["Account_Type"] = brk_df["Account_Type"].astype(str).str.strip().str.upper()
        brk_df["Amount"] = pd.to_numeric(brk_df["Amount"], errors="coerce").fillna(0.0)

        con_12m = brk_df[
            (brk_df["month_year"].isin(last_12_months)) & (brk_df["Code"] == "CON")
        ].copy()

        n_months = max(len(last_12_months), 1)
        avg_oa = con_12m[con_12m["Account_Type"] == "OA"]["Amount"].sum() / n_months
        avg_sa = con_12m[con_12m["Account_Type"] == "SA"]["Amount"].sum() / n_months
        avg_ma = con_12m[con_12m["Account_Type"] == "MA"]["Amount"].sum() / n_months
        avg_total_con = avg_oa + avg_sa + avg_ma

        pct_oa = (avg_oa / avg_total_con * 100) if avg_total_con > 0 else 0.0
        pct_sa = (avg_sa / avg_total_con * 100) if avg_total_con > 0 else 0.0
        pct_ma = (avg_ma / avg_total_con * 100) if avg_total_con > 0 else 0.0

        # Page Title & Subtitle
        st.markdown(
            "<div style='margin-bottom: 12px;'>"
            "  <div style='color: #F5F5F5; font-size: 2.0rem; font-weight: 800; line-height: 1.15;'>CPF</div>"
            "  <div style='color: #A3A3A3; font-size: 0.95rem; margin-top: 2px;'>Planning Retirement</div>"
            "</div>",
            unsafe_allow_html=True,
        )

        # ==========================================
        # ROW 1: Borderless Total Current CPF (Left) | Current OA, SA, MA Balances (Right)
        # ==========================================
        top_left, top_right = st.columns([1.25, 2.35], gap="medium")

        with top_left:
            st.markdown(
                f"<div style='padding: 4px 2px; margin-bottom: 14px;'>"
                f"  <div style='color: #A3A3A3; font-size: 0.92rem; font-weight: 500; margin-bottom: 4px;'>Total Current CPF ({latest_month_label})</div>"
                f"  <div style='color: #F5F5F5; font-size: 2.65rem; font-weight: 800; line-height: 1.1; margin-bottom: 8px;'>S${latest_cpf_total:,.2f}</div>"
                f"  <div style='display: inline-block; background-color: {delta_bg}; color: {delta_col}; border-radius: 6px; padding: 4px 10px; font-size: 0.83rem; font-weight: 600;'>{delta_arrow} {delta_str}</div>"
                f"</div>",
                unsafe_allow_html=True,
            )

        with top_right:
            st.markdown(
                f"<div style='color:#A3A3A3; font-size:0.85rem; font-weight:600; margin-bottom: 6px;'>Account Balances ({latest_month_label})</div>",
                unsafe_allow_html=True,
            )
            bal_cols = st.columns(3, gap="small")
            bal_cards = [
                ("Ordinary Account (OA)", latest_oa, oa_share, "#1DB954"),
                ("Special Account (SA)", latest_sa, sa_share, "#38BDF8"),
                ("MediSave Account (MA)", latest_ma, ma_share, "#F59E0B"),
            ]

            for idx, (title, val, share, accent_col) in enumerate(bal_cards):
                with bal_cols[idx]:
                    st.markdown(
                        f"<div style='background-color: #181818; border-left: 4px solid {accent_col}; border-radius: 10px; padding: 12px 14px; margin-bottom: 14px;'>"
                        f"  <div style='color: #A3A3A3; font-size: 0.78rem; margin-bottom: 3px;'>{title}</div>"
                        f"  <div style='color: #F5F5F5; font-size: 1.38rem; font-weight: 700; white-space: nowrap;'>S${val:,.2f}</div>"
                        f"  <div style='color: {accent_col}; font-size: 0.82rem; font-weight: 600; margin-top: 2px;'>{share:.1f}% of CPF</div>"
                        f"</div>",
                        unsafe_allow_html=True,
                    )

        # ==========================================
        # ROW 2: Avg Monthly Contribution (12M) Cards Below
        # ==========================================
        st.markdown(
            "<div style='color:#A3A3A3; font-size:0.85rem; font-weight:600; margin-bottom: 6px;'>Avg Monthly Contribution (12M)</div>",
            unsafe_allow_html=True,
        )
        con_cols = st.columns(4, gap="medium")
        con_cards = [
            ("Total Monthly CON", avg_total_con, None, "#F5F5F5"),
            ("Ordinary Account (OA)", avg_oa, pct_oa, "#1DB954"),
            ("Special Account (SA)", avg_sa, pct_sa, "#38BDF8"),
            ("MediSave Account (MA)", avg_ma, pct_ma, "#F59E0B"),
        ]

        for idx, (title, val, pct, accent_col) in enumerate(con_cards):
            pct_badge = (
                f"<span style='color: {accent_col}; font-size: 0.88rem; font-weight: 600; margin-left: 6px;'>({pct:.1f}%)</span>"
                if pct is not None
                else ""
            )
            with con_cols[idx]:
                st.markdown(
                    f"<div style='background-color: #181818; border-left: 4px solid {accent_col}; border-radius: 10px; padding: 11px 14px; margin-bottom: 18px;'>"
                    f"  <div style='color: #A3A3A3; font-size: 0.78rem; margin-bottom: 2px;'>{title}</div>"
                    f"  <div style='color: #F5F5F5; font-size: 1.3rem; font-weight: 700; white-space: nowrap;'>S${val:,.2f}{pct_badge}</div>"
                    f"</div>",
                    unsafe_allow_html=True,
                )

        # ==========================================
        # ROW 3: 12-Month Stacked Bar (Left) | Past 2 Years Movement Table (Right)
        # ==========================================
        bot_left, bot_right = st.columns([1.65, 1.15], gap="medium")

        with bot_left:
            st.markdown(
                "<div style='color:#F5F5F5; font-size:1.2rem; font-weight:700; margin-bottom: 8px;'>CPF Cumulative Balance (Last 12 Months)</div>",
                unsafe_allow_html=True,
            )

            if not cum_12m.empty:
                piv_cum = (
                    cum_12m.pivot_table(
                        index="month_year",
                        columns="Account_Type",
                        values="Cumulative_Amount",
                        aggfunc="sum",
                    )
                    .fillna(0.0)
                    .sort_index()
                )
                for acct in ["OA", "SA", "MA"]:
                    if acct not in piv_cum.columns:
                        piv_cum[acct] = 0.0

                piv_cum["Total"] = piv_cum["OA"] + piv_cum["SA"] + piv_cum["MA"]
                x_labels = [dt.strftime("%b %y") for dt in piv_cum.index]

                acct_colors = {
                    "OA": "#1DB954",
                    "SA": "#38BDF8",
                    "MA": "#F59E0B",
                }

                fig_cpf_stack = go.Figure()

                # Add all 12 months of stacked bars for OA, SA, MA (no inside bar labels)
                for acct in ["OA", "SA", "MA"]:
                    fig_cpf_stack.add_trace(
                        go.Bar(
                            x=x_labels,
                            y=piv_cum[acct],
                            name=acct,
                            marker_color=acct_colors[acct],
                            hovertemplate=f"<b>{acct}</b> (%{{x}}): S$%{{y:,.2f}}<extra></extra>",
                        )
                    )

                # Combined Total label above the last month bar only
                latest_tot = piv_cum["Total"].iloc[-1]
                fig_cpf_stack.add_trace(
                    go.Scatter(
                        x=[x_labels[-1]],
                        y=[latest_tot],
                        mode="text",
                        text=[f"<b>S${latest_tot:,.0f}</b>"],
                        textposition="top center",
                        textfont=dict(color="#F5F5F5", size=14, family="sans-serif"),
                        showlegend=False,
                        hoverinfo="skip",
                    )
                )

                max_tot = piv_cum["Total"].max()
                fig_cpf_stack = style_fig(fig_cpf_stack, height=410)
                fig_cpf_stack.update_layout(
                    barmode="stack",
                    xaxis_title="",
                    yaxis_title="Cumulative Balance (SGD)",
                    yaxis_tickprefix="S$",
                    yaxis_tickformat=",.0f",
                    yaxis_range=[0, max_tot * 1.18],
                    hovermode="x unified",
                    margin=dict(t=25, b=15, l=10, r=35),
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
                )
                st.plotly_chart(fig_cpf_stack, use_container_width=True, config={"displayModeBar": False})

        with bot_right:
            st.markdown(
                "<div style='color:#F5F5F5; font-size:1.2rem; font-weight:700; margin-bottom: 8px;'>CPF Movements (Past 2 Years)</div>",
                unsafe_allow_html=True,
            )

            mov_df = brk_df[~brk_df["Code"].isin(["CON", "BAL"])].copy()
            if not mov_df.empty:
                mov_df["Year"] = mov_df["month_year"].dt.year
                last_2_yrs = sorted(mov_df["Year"].unique())[-2:]
                mov_df = mov_df[mov_df["Year"].isin(last_2_yrs)].copy()
                mov_df["Year_Str"] = mov_df["Year"].astype(str)

                mov_pivot = mov_df.pivot_table(
                    index="Code",
                    columns="Year_Str",
                    values="Amount",
                    aggfunc="sum",
                    fill_value=0.0,
                )

                year_cols = sorted(mov_pivot.columns.tolist())
                mov_pivot = mov_pivot[year_cols]
                mov_pivot["Total"] = mov_pivot.sum(axis=1)
                mov_pivot = mov_pivot.reset_index()

                header_cells = "".join(
                    [
                        f"<th style='padding: 6px 4px; border: none; text-align: right;'>{col}</th>"
                        for col in year_cols + ["Total"]
                    ]
                )

                body_rows = []
                for _, r in mov_pivot.iterrows():
                    code_str = r["Code"]
                    val_cells = []
                    for col in year_cols + ["Total"]:
                        v = r[col]
                        v_col = "#1DB954" if v > 0 else ("#FB7185" if v < 0 else "#A3A3A3")
                        v_str = f"+S${v:,.2f}" if v > 0 else (f"-S${abs(v):,.2f}" if v < 0 else "S$0.00")
                        fw = "700" if col == "Total" else "600"
                        val_cells.append(
                            f"<td style='padding: 7px 4px; border: none; color: {v_col}; font-weight: {fw}; text-align: right; white-space: nowrap;'>{v_str}</td>"
                        )
                    body_rows.append(
                        f"<tr><td style='padding: 7px 4px; border: none; color: #F5F5F5; font-weight: 700;'>{code_str}</td>{''.join(val_cells)}</tr>"
                    )

                mov_card_html = (
                    f"<div style='background-color: #181818; border-radius: 12px; padding: 14px 12px; height: 410px; max-height: 410px; box-sizing: border-box; overflow: hidden; display: flex; flex-direction: column;'>"
                    f"  <div style='overflow-y: auto; flex: 1; min-height: 0;'>"
                    f"    <table style='width: 100%; border-collapse: collapse; border: none; font-size: 0.8rem;'>"
                    f"      <thead>"
                    f"        <tr style='color: #8E8E8E; font-size: 0.75rem; text-align: left;'>"
                    f"          <th style='padding: 6px 4px; border: none;'>Code</th>"
                    f"          {header_cells}"
                    f"        </tr>"
                    f"      </thead>"
                    f"      <tbody>{''.join(body_rows)}</tbody>"
                    f"    </table>"
                    f"  </div>"
                    f"</div>"
                )
                st.markdown(mov_card_html, unsafe_allow_html=True)
            else:
                st.info("No CPF movements found outside of CON and BAL.")
    else:
        st.warning("CPF datasets (`cpf_grouped_monthly.csv` or `summary.csv`) are empty.")

elif active_page == "📋  Projection":  # Replace with your exact Projection page/tab check
    # Section Title & Subtitle
    st.markdown(
        "<div style='margin-bottom: 14px;'>"
        "  <div style='color: #F5F5F5; font-size: 2.0rem; font-weight: 800; line-height: 1.15;'>Projection</div>"
        "  <div style='color: #A3A3A3; font-size: 0.95rem; margin-top: 2px;'>HDB Home Affordability & Capital Planning</div>"
        "</div>",
        unsafe_allow_html=True,
    )

    # 1. Auto-extract latest CPF OA Balance & 12M Avg OA CON directly from CPF dataframes
    default_oa_bal = 0.0
    default_oa_con = 0.0

    if not cpf_cum_df.empty:
        c_df = cpf_cum_df.copy()
        c_df["month_year"] = pd.to_datetime(c_df["month_year"])
        c_df["Account_Type"] = c_df["Account_Type"].astype(str).str.strip().str.upper()
        c_df["Cumulative_Amount"] = pd.to_numeric(c_df["Cumulative_Amount"], errors="coerce").fillna(0.0)

        valid_cpf_mos = sorted(c_df["month_year"].dropna().unique())
        if valid_cpf_mos:
            latest_cpf_mo = valid_cpf_mos[-1]
            default_oa_bal = float(
                c_df[(c_df["month_year"] == latest_cpf_mo) & (c_df["Account_Type"] == "OA")]["Cumulative_Amount"].sum()
            )
            last_12_cpf_mos = valid_cpf_mos[-12:]

            if not cpf_breakdown_df.empty:
                b_df = cpf_breakdown_df.copy()
                b_df["month_year"] = pd.to_datetime(b_df["month_year"])
                b_df["Code"] = b_df["Code"].astype(str).str.strip().str.upper()
                b_df["Account_Type"] = b_df["Account_Type"].astype(str).str.strip().str.upper()
                b_df["Amount"] = pd.to_numeric(b_df["Amount"], errors="coerce").fillna(0.0)

                oa_con_12m = b_df[
                    (b_df["month_year"].isin(last_12_cpf_mos))
                    & (b_df["Code"] == "CON")
                    & (b_df["Account_Type"] == "OA")
                ]["Amount"].sum()
                default_oa_con = float(oa_con_12m / max(len(last_12_cpf_mos), 1))

    # 2. Auto-extract Cash, Investment Portfolio, 12M Avg Salary & 12M Avg Expenses
    latest_mo_row = monthly_df.sort_values("month_year").iloc[-1] if not monthly_df.empty else pd.Series(dtype=float)
    default_cash = float(latest_mo_row.get("saving", 0.0) + max(latest_mo_row.get("ending_cash_balance", 0.0), 0.0))
    default_inv = float(latest_mo_row.get("ending_total_assets", 0.0))

    recent_12_exp = exp_monthly_df.sort_values("month_year").tail(12) if not exp_monthly_df.empty else pd.DataFrame()
    default_salary = (
        float(recent_12_exp["salary"].replace(0, pd.NA).dropna().mean())
        if not recent_12_exp.empty and recent_12_exp["salary"].notna().any()
        else float(latest_mo_row.get("salary", 5000.0))
    )
    default_expense = (
        float(recent_12_exp["Total_Expense"].mean())
        if not recent_12_exp.empty
        else float(latest_mo_row.get("Total_Expense", 2000.0))
    )

    # ==========================================
    # HDB Home Affordability Calculator (2.6% HDB Interest)
    # ==========================================
    st.markdown(
        "<div style='color:#F5F5F5; font-size:1.25rem; font-weight:700; margin-top: 8px; margin-bottom: 12px;'>"
        "HDB Affordability Calculator (2.6% HDB Loan)"
        "</div>",
        unsafe_allow_html=True,
    )

    calc_left, calc_right = st.columns([1.15, 1.35], gap="large")

    with calc_left:
        c1, c2 = st.columns(2)
        with c1:
            in_salary = st.number_input("Gross Monthly Salary (S$)", min_value=0.0, value=round(default_salary, 2), step=200.0, key="proj_sal")
            in_oa_bal = st.number_input("Current CPF OA Balance (S$)", min_value=0.0, value=round(default_oa_bal, 2), step=1000.0, key="proj_oa_bal")
            in_cash = st.number_input("Current Cash Savings (S$)", min_value=0.0, value=round(default_cash, 2), step=1000.0, key="proj_cash")
        with c2:
            in_expense = st.number_input("Avg Monthly Expense 12M (S$)", min_value=0.0, value=round(default_expense, 2), step=100.0, key="proj_exp")
            in_oa_con = st.number_input("Avg Monthly OA CON 12M (S$)", min_value=0.0, value=round(default_oa_con, 2), step=100.0, key="proj_oa_con")
            tenure_yrs = st.slider("HDB Loan Tenure (Years)", min_value=5, max_value=25, value=25, step=1, key="proj_tenure")

        st.markdown(
            f"<div style='color:#D4D4D4; font-size:0.88rem; margin-top: 8px;'>"
            f"Investment Portfolio Available: <b>S${default_inv:,.2f}</b>"
            f"</div>",
            unsafe_allow_html=True,
        )
        liq_pct = st.slider(
            "Liquidate Investment Portfolio (%)",
            min_value=0,
            max_value=100,
            value=20,
            step=5,
            key="proj_liq_slider",
            help="Slide to simulate cashing out part of your investments for downpayment & Buyer's Stamp Duty.",
        )

        enforce_cashflow = st.checkbox(
            "Cap mortgage so total expenses + mortgage ≤ Salary",
            value=True,
            key="proj_cf_cap",
            help="Ensures your monthly budget stays cash-flow positive after paying both expenses and mortgage.",
        )

    # Core Affordability Calculations (2.6% HDB Interest, 30% MSR, 75% LTV, Tiered BSD)
    hdb_rate = 0.026
    r_mo = hdb_rate / 12.0
    n_mo = tenure_yrs * 12

    msr_limit_pmt = 0.30 * in_salary
    if enforce_cashflow:
        net_cash_surplus = max(in_salary - in_expense, 0.0)
        max_monthly_pmt = min(msr_limit_pmt, net_cash_surplus + in_oa_con)
    else:
        max_monthly_pmt = msr_limit_pmt

    max_loan_by_income = (
        max_monthly_pmt * (1 - (1 + r_mo) ** (-n_mo)) / r_mo
        if max_monthly_pmt > 0
        else 0.0
    )

    liq_amount = default_inv * (liq_pct / 100.0)
    total_upfront_funds = in_oa_bal + in_cash + liq_amount

    def calc_sg_bsd(price):
        if price <= 0:
            return 0.0
        tiers = [
            (180000, 0.01),
            (180000, 0.02),
            (640000, 0.03),
            (500000, 0.04),
            (1500000, 0.05),
        ]
        bsd = 0.0
        rem = price
        for cap, rate in tiers:
            taxable = min(rem, cap)
            bsd += taxable * rate
            rem -= taxable
            if rem <= 0:
                break
        if rem > 0:
            bsd += rem * 0.06
        return bsd

    low, high = 0.0, 5_000_000.0
    for _ in range(50):
        mid = (low + high) / 2.0
        req_loan = min(max_loan_by_income, 0.75 * mid)
        req_downpayment = mid - req_loan
        req_bsd = calc_sg_bsd(mid)
        if (req_downpayment + req_bsd) <= total_upfront_funds:
            low = mid
        else:
            high = mid

    max_house_price = low
    final_loan = min(max_loan_by_income, 0.75 * max_house_price)
    final_downpayment = max_house_price - final_loan
    final_bsd = calc_sg_bsd(max_house_price)
    actual_monthly_pmt = (
        final_loan * r_mo / (1 - (1 + r_mo) ** (-n_mo))
        if final_loan > 0
        else 0.0
    )
    cash_topup_mo = max(actual_monthly_pmt - in_oa_con, 0.0)
    binding_constraint = (
        "Monthly Income / MSR Limit (30%)"
        if max_loan_by_income < 0.75 * max_house_price
        else "Upfront Cash & CPF Downpayment (25% LTV + BSD)"
    )

    with calc_right:
        st.markdown(
            f"<div style='background-color: #181818; border-left: 5px solid #1DB954; border-radius: 12px; padding: 16px 20px; margin-bottom: 14px;'>"
            f"  <div style='color: #A3A3A3; font-size: 0.88rem; margin-bottom: 4px;'>Maximum Affordable HDB Price</div>"
            f"  <div style='color: #1DB954; font-size: 2.5rem; font-weight: 800; line-height: 1.1;'>S${max_house_price:,.0f}</div>"
            f"  <div style='color: #A3A3A3; font-size: 0.8rem; margin-top: 6px;'>Limiting Factor: <span style='color: #F5F5F5; font-weight: 600;'>{binding_constraint}</span></div>"
            f"</div>",
            unsafe_allow_html=True,
        )

        m1, m2 = st.columns(2, gap="small")
        with m1:
            st.markdown(
                f"<div style='background-color: #181818; border-radius: 10px; padding: 12px 14px; margin-bottom: 10px;'>"
                f"  <div style='color: #A3A3A3; font-size: 0.78rem;'>HDB Loan Amount (2.6%)</div>"
                f"  <div style='color: #F5F5F5; font-size: 1.3rem; font-weight: 700;'>S${final_loan:,.0f}</div>"
                f"  <div style='color: #38BDF8; font-size: 0.78rem; margin-top: 2px;'>{(final_loan / max_house_price * 100 if max_house_price > 0 else 0):.1f}% LTV</div>"
                f"</div>",
                unsafe_allow_html=True,
            )
            st.markdown(
                f"<div style='background-color: #181818; border-radius: 10px; padding: 12px 14px;'>"
                f"  <div style='color: #A3A3A3; font-size: 0.78rem;'>Monthly Mortgage</div>"
                f"  <div style='color: #F5F5F5; font-size: 1.3rem; font-weight: 700;'>S${actual_monthly_pmt:,.2f}/mo</div>"
                f"  <div style='color: #A3A3A3; font-size: 0.78rem; margin-top: 2px;'>OA covers S${min(actual_monthly_pmt, in_oa_con):,.0f} • Cash top-up S${cash_topup_mo:,.0f}</div>"
                f"</div>",
                unsafe_allow_html=True,
            )

        with m2:
            st.markdown(
                f"<div style='background-color: #181818; border-radius: 10px; padding: 12px 14px; margin-bottom: 10px;'>"
                f"  <div style='color: #A3A3A3; font-size: 0.78rem;'>Total Upfront Funds Used</div>"
                f"  <div style='color: #F5F5F5; font-size: 1.3rem; font-weight: 700;'>S${(final_downpayment + final_bsd):,.0f}</div>"
                f"  <div style='color: #F59E0B; font-size: 0.78rem; margin-top: 2px;'>Downpayment S${final_downpayment:,.0f} + BSD S${final_bsd:,.0f}</div>"
                f"</div>",
                unsafe_allow_html=True,
            )
            st.markdown(
                f"<div style='background-color: #181818; border-radius: 10px; padding: 12px 14px;'>"
                f"  <div style='color: #A3A3A3; font-size: 0.78rem;'>Investments Liquidated ({liq_pct}%)</div>"
                f"  <div style='color: #F5F5F5; font-size: 1.3rem; font-weight: 700;'>S${liq_amount:,.0f}</div>"
                f"  <div style='color: #1DB954; font-size: 0.78rem; margin-top: 2px;'>Remaining Portfolio: S${(default_inv - liq_amount):,.0f}</div>"
                f"</div>",
                unsafe_allow_html=True,
            )
