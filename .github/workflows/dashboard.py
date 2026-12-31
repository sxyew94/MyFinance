import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="XY Finance", layout="wide")

# ==========================================
# Neutral Charcoal & Crisp Off-White Theme CSS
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

    /* Left Sidebar Navigation Styling (Narrow + Pill Highlight, No Radio Circle) */
    section[data-testid="stSidebar"] {
        background-color: #161616 !important;
        border-right: 1px solid #2A2A2A !important;
        min-width: 210px !important;
        max-width: 210px !important;
        width: 210px !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] {
        gap: 6px;
        width: 100%;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label {
        background-color: transparent;
        border: 1px solid transparent;
        border-radius: 10px;
        padding: 10px 12px;
        width: 100%;
        cursor: pointer;
        transition: all 0.15s ease;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
        background-color: #222222;
    }

    /* Completely Hide Radio Circle Input & Dot */
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label > div:first-child,
    section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child {
        display: none !important;
    }

    /* Active Selected Item: Subtle Green Pill + Bright Green Text */
    section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
        background-color: rgba(29, 185, 84, 0.14) !important;
        border: 1px solid rgba(29, 185, 84, 0.45) !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p,
    section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) * {
        color: #1DB954 !important;
        font-weight: 700 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
# ==========================================
# Left Sidebar Menu
# ==========================================
with st.sidebar:
    st.markdown(
        """
        <div style="padding: 6px 4px 18px 4px; border-bottom: 1px solid #2A2A2A; margin-bottom: 16px;">
            <div style="font-size: 1.65rem; font-weight: 800; font-style: italic; letter-spacing: -0.5px;">
                <span style="color: #F5F5F5;">XY</span><span style="color: #1DB954;">Finance</span>
            </div>
            <div style="color: #A3A3A3; font-size: 0.78rem; margin-top: 2px;">
                Personal Wealth Tracker
            </div>
        </div>
        <div style="color: #737373; font-size: 0.72rem; font-weight: 700; letter-spacing: 1px; margin-bottom: 8px; padding-left: 6px;">
            MENU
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
            "📋  Key Metrics",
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
    inv_summary_df = pd.read_csv("data/processed/investment_summary.csv")
    cpf_cum_df = pd.read_csv("data/processed/cpf_grouped_monthly.csv")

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

    return monthly_df, cpf_breakdown_df, expense_df, exp_monthly_df, inv_summary_df, cpf_cum_df

monthly_df, cpf_breakdown_df, expense_df, exp_monthly_df, inv_summary_df, cpf_cum_df = load_data()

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
        inv_mo = inv_summary_df[inv_summary_df["month_year"] == curr_date].copy()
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
                    textfont=dict(color="#F5F5F5", size=15),
                    outsidetextfont=dict(color="#F5F5F5", size=15),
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
                margin=dict(t=65, b=40, l=45, r=45),
            )
            st.plotly_chart(fig_asset_pie, use_container_width=True, config={"displayModeBar": False})



elif active_page == "💸  Expense":
    if expense_df.empty:
        st.warning("No expense data found in data/processed/gsheet_expense.csv.")
    else:
        # Initialize cross-filter state keys
        if "exp_sel_month" not in st.session_state:
            st.session_state["exp_sel_month"] = None
        if "exp_sel_cat" not in st.session_state:
            st.session_state["exp_sel_cat"] = None

        expense_df["Year"] = expense_df["month_year"].dt.year
        exp_years = sorted(expense_df["Year"].dropna().astype(int).unique(), reverse=True)

        this_year = pd.Timestamp.today().year
        default_yr_idx = exp_years.index(this_year) if this_year in exp_years else 0

        # Header + Active Filter Indicator + Year Selector
        exp_head_col, exp_reset_col, exp_yr_col = st.columns([2.4, 0.8, 0.8])
        with exp_head_col:
            st.subheader("Expense Analysis")
            active_tags = []
            if st.session_state["exp_sel_month"]:
                active_tags.append(f"Month: **{st.session_state['exp_sel_month']}**")
            if st.session_state["exp_sel_cat"]:
                active_tags.append(f"Category: **{st.session_state['exp_sel_cat']}**")
            if active_tags:
                st.caption("Filtered by " + " • ".join(active_tags) + " (double-click chart or click Reset)")

        with exp_reset_col:
            if st.session_state["exp_sel_month"] or st.session_state["exp_sel_cat"]:
                st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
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

        # Apply Category filter if a category bar is clicked
        if sel_cat:
            curr_yr_cat_filtered = curr_yr_all[curr_yr_all["Category"] == sel_cat].copy()
            prev_yr_cat_filtered = prev_yr_all[prev_yr_all["Category"] == sel_cat].copy()
        else:
            curr_yr_cat_filtered = curr_yr_all
            prev_yr_cat_filtered = prev_yr_all

        # Apply Month filter if a monthly bar is clicked
        if sel_mo:
            curr_yr_view = curr_yr_cat_filtered[
                curr_yr_cat_filtered["month_year"].dt.strftime("%b %Y") == sel_mo
            ].copy()
        else:
            curr_yr_view = curr_yr_cat_filtered

        # Completed months (< current month) for Avg Monthly Expense & YoY % Change
        current_month_start = pd.Timestamp.today().to_period("M").to_timestamp()
        curr_yr_completed = curr_yr_cat_filtered[curr_yr_cat_filtered["month_year"] < current_month_start].copy()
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

        # Build Monthly Expense Bar Chart (responds to Category click)
        yr_monthly_df = exp_monthly_df[exp_monthly_df["month_year"].dt.year == selected_exp_year].copy()
        yr_monthly_df = yr_monthly_df.sort_values("month_year", ascending=True).reset_index(drop=True)

        fig_mo_exp = None
        if not yr_monthly_df.empty:
            yr_monthly_df["Month_Label"] = yr_monthly_df["month_year"].dt.strftime("%b %Y")
            if sel_cat:
                cat_mo_map = (
                    curr_yr_cat_filtered.groupby("month_year")["Amount"]
                    .sum()
                    .to_dict()
                )
                yr_monthly_df["Plot_Expense"] = yr_monthly_df["month_year"].map(cat_mo_map).fillna(0.0)
            else:
                yr_monthly_df["Plot_Expense"] = yr_monthly_df["Total_Expense"]

            month_bar_colors = []
            for _, row in yr_monthly_df.iterrows():
                is_selected = (sel_mo is None) or (row["Month_Label"] == sel_mo)
                if sel_cat:
                    base_c = "#1DB954"
                else:
                    base_c = "#FB7185" if row["Plot_Expense"] > row["Budget_Limit"] else "#1DB954"
                month_bar_colors.append(base_c if is_selected else "#2A2A2A")

            fig_mo_exp = go.Figure()
            fig_mo_exp.add_trace(
                go.Bar(
                    x=yr_monthly_df["Month_Label"],
                    y=yr_monthly_df["Plot_Expense"],
                    name=sel_cat if sel_cat else "Actual Expense",
                    marker_color=month_bar_colors,
                    text=yr_monthly_df["Plot_Expense"].apply(lambda v: f"S${v:,.0f}"),
                    textposition="outside",
                    textfont=dict(color="#F5F5F5", size=11),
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
            fig_mo_exp = style_fig(fig_mo_exp, height=610)
            max_mo_y = max(
                yr_monthly_df["Plot_Expense"].max(),
                0 if sel_cat else yr_monthly_df["Budget_Limit"].max(),
                100,
            )
            mo_title = (
                f"Monthly {sel_cat} Spend ({selected_exp_year})"
                if sel_cat
                else f"Monthly Expenses vs. Budget Limit ({selected_exp_year} • Click Bar to Filter)"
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
        # ROW 1: Left Column (2 KPIs + Cumulative Line) | Right Column (Interactive Monthly Bar)
        # ==========================================
        r1_left, r1_right = st.columns([1.15, 2.35])

        with r1_left:
            # 1. Avg Monthly Expense (borderless hero KPI)
            kpi_scope = f" • {sel_cat}" if sel_cat else ""
            avg_val_color = "#FB7185" if exp_diff > 0 else ("#1DB954" if exp_diff < 0 else "#F5F5F5")

            st.markdown(
                f"""
                <div style="padding: 8px 4px; margin-bottom: 10px;">
                    <div style="color: #A3A3A3; font-size: 1.0rem; font-weight: 500; margin-bottom: 6px;">
                        Avg Monthly Expense ({selected_exp_year}{kpi_scope})
                    </div>
                    <div style="color: {avg_val_color}; font-size: 3.1rem; font-weight: 800; line-height: 1.1; margin-bottom: 10px;">
                        S${curr_avg_monthly:,.0f}
                    </div>
                    <div style="display: inline-block; background-color: {exp_delta_bg}; color: {exp_delta_color}; border-radius: 6px; padding: 4px 10px; font-size: 0.85rem; font-weight: 600;">
                        {exp_arrow} {exp_delta_text}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # 2. Cumulative Budget Sparkline (no axes)
            if not yr_monthly_df.empty:
                latest_cum = yr_monthly_df["Cum_Overspend"].iloc[-1]
                latest_mo_label = yr_monthly_df["Month_Label"].iloc[-1]
                latest_color = "#4ADE80" if latest_cum >= 0 else "#FB7185"
                latest_prefix = "+" if latest_cum > 0 else ("-" if latest_cum < 0 else "")
                latest_str = f"{latest_prefix}S${abs(latest_cum):,.0f}"

                pt_colors = ["#4ADE80" if v >= 0 else "#FB7185" for v in yr_monthly_df["Cum_Overspend"]]
                pt_labels = [""] * (len(yr_monthly_df) - 1) + [latest_str]
                pt_sizes = [6] * (len(yr_monthly_df) - 1) + [10]

                fig_cum_exp = go.Figure()
                fig_cum_exp.add_hline(y=0, line_dash="dash", line_color="#A3A3A3", line_width=1.2)
                fig_cum_exp.add_trace(
                    go.Scatter(
                        x=yr_monthly_df["Month_Label"],
                        y=yr_monthly_df["Cum_Overspend"],
                        mode="lines+markers+text",
                        line=dict(color=latest_color, width=2.5),
                        marker=dict(color=pt_colors, size=pt_sizes, line=dict(color="#181818", width=1.2)),
                        text=pt_labels,
                        textposition="top left",
                        textfont=dict(color=latest_color, size=24, family="sans-serif"),
                        customdata=yr_monthly_df["Monthly_Diff"],
                        hovertemplate="%{x}<br>Monthly Diff: S$%{customdata:+,.0f}<br>All-Time Cumulative: S$%{y:+,.0f}<extra></extra>",
                    )
                )
                fig_cum_exp = style_fig(fig_cum_exp, height=195)
                min_cum = min(yr_monthly_df["Cum_Overspend"].min(), 0)
                max_cum = max(yr_monthly_df["Cum_Overspend"].max(), 0)
                cum_pad = max((max_cum - min_cum) * 0.28, 200)
                fig_cum_exp.update_layout(
                    title=dict(
                        text=f"Cumulative Budget ({latest_mo_label}: <span style='color:{latest_color};'>{latest_str}</span>)",
                        font=dict(size=14),
                    ),
                    margin=dict(t=42, b=10, l=10, r=15),
                    xaxis=dict(visible=False),
                    yaxis=dict(visible=False, range=[min_cum - cum_pad, max_cum + cum_pad]),
                    showlegend=False,
                )
                st.plotly_chart(fig_cum_exp, use_container_width=True, config={"displayModeBar": False})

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
            fig_seg = style_fig(fig_seg, height=265)
            fig_seg.update_layout(
                showlegend=False,
                margin=dict(t=55, b=10, l=20, r=20),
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
                cat_base_df = curr_yr_all[curr_yr_all["month_year"] < current_month_start].copy()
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
                    (expense_df["Year"] == selected_exp_year) & (expense_df["month_year"] < current_month_start)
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

            with st.container(border=True):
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
                        textfont=dict(color="#F5F5F5", size=10),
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
                    xaxis=dict(tickangle=-35, automargin=True, tickfont=dict(size=10)),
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

                # YoY % Change Metrics Directly Below Vertical Bar Chart
                if prev_months_count > 0 and yoy_lookup:
                    st.markdown(
                        f"<div style='color:#A3A3A3; font-size:0.88rem; font-weight:600; margin: 6px 0 10px 4px;'>"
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

                    pos_col, neg_col = st.columns(2)

                    with pos_col:
                        st.markdown(
                            "<div style='color:#FB7185; font-size:0.8rem; font-weight:700; margin-bottom:8px;'>"
                            "▲ Higher Spend (Most → Least)"
                            "</div>",
                            unsafe_allow_html=True,
                        )
                        for c_name, pct_val, label_str, c_avg, p_avg in pos_items:
                            txt_col, bg_col = get_yoy_style(pct_val, label_str)
                            st.markdown(
                                f"""
                                <div title="{selected_exp_year}: S${c_avg:,.0f}/mo vs {selected_exp_year-1}: S${p_avg:,.0f}/mo" style="
                                    background-color: #121212;
                                    border: 1px solid #2A2A2A;
                                    border-radius: 8px;
                                    padding: 8px 10px;
                                    margin-bottom: 8px;
                                    display: flex;
                                    justify-content: space-between;
                                    align-items: center;
                                ">
                                    <div style="overflow: hidden; padding-right: 6px;">
                                        <div style="color: #F5F5F5; font-size: 0.82rem; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">
                                            {c_name}
                                        </div>
                                        <div style="color: #A3A3A3; font-size: 0.72rem;">
                                            S${c_avg:,.0f}/mo
                                        </div>
                                    </div>
                                    <div style="
                                        background-color: {bg_col};
                                        color: {txt_col};
                                        border-radius: 5px;
                                        padding: 3px 8px;
                                        font-size: 0.78rem;
                                        font-weight: 700;
                                        white-space: nowrap;
                                    ">
                                        ▲ {label_str}
                                    </div>
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )

                    with neg_col:
                        st.markdown(
                            "<div style='color:#4ADE80; font-size:0.8rem; font-weight:700; margin-bottom:8px;'>"
                            "▼ Lower Spend (Most → Least)"
                            "</div>",
                            unsafe_allow_html=True,
                        )
                        for c_name, pct_val, label_str, c_avg, p_avg in neg_items:
                            txt_col, bg_col = get_yoy_style(pct_val, label_str)
                            st.markdown(
                                f"""
                                <div title="{selected_exp_year}: S${c_avg:,.0f}/mo vs {selected_exp_year-1}: S${p_avg:,.0f}/mo" style="
                                    background-color: #121212;
                                    border: 1px solid #2A2A2A;
                                    border-radius: 8px;
                                    padding: 8px 10px;
                                    margin-bottom: 8px;
                                    display: flex;
                                    justify-content: space-between;
                                    align-items: center;
                                ">
                                    <div style="overflow: hidden; padding-right: 6px;">
                                        <div style="color: #F5F5F5; font-size: 0.82rem; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">
                                            {c_name}
                                        </div>
                                        <div style="color: #A3A3A3; font-size: 0.72rem;">
                                            S${c_avg:,.0f}/mo
                                        </div>
                                    </div>
                                    <div style="
                                        background-color: {bg_col};
                                        color: {txt_col};
                                        border-radius: 5px;
                                        padding: 3px 8px;
                                        font-size: 0.78rem;
                                        font-weight: 700;
                                        white-space: nowrap;
                                    ">
                                        ▼ {label_str}
                                    </div>
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )
                else:
                    st.info(f"No {selected_exp_year - 1} expense data available to calculate category % change.")




        # ==========================================
        # ROW 2: Needs/Wants Pie + Notes Stacked Below (Same Width as Top KPIs)
        # ==========================================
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
        # ==========================================
        # ROW 3: Interactive Category Monthly Avg Bar + Last Year Green Benchmark Line
        # ==========================================
        if sel_mo:
            cat_base_df = curr_yr_all[curr_yr_all["month_year"].dt.strftime("%b %Y") == sel_mo].copy()
            cat_divisor = 1
        else:
            cat_base_df = curr_yr_all[curr_yr_all["month_year"] < current_month_start].copy()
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
                (expense_df["Year"] == selected_exp_year) & (expense_df["month_year"] < current_month_start)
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

        with st.container(border=True):
            bar_col, metric_col = st.columns([1.45, 1.55])
            dynamic_h = max(440, len(cat_summary) * 32 + 90)

            with bar_col:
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
                        x=cat_summary["Avg_Amount"],
                        y=cat_summary["Category"],
                        orientation="h",
                        name=f"{selected_exp_year} Avg/Mo",
                        marker_color=bar_colors,
                        text=cat_summary["Avg_Amount"].apply(lambda v: f"S${v:,.0f}"),
                        textposition="outside",
                        cliponaxis=False,
                        textfont=dict(color="#F5F5F5", size=11),
                        customdata=cat_summary["Prev_Avg"],
                        hovertemplate=(
                            "%{y}<br>"
                            f"{selected_exp_year} Avg/Mo: S$%{{x:,.0f}}<br>"
                            f"{selected_exp_year - 1} Avg/Mo: S$%{{customdata:,.0f}}<extra></extra>"
                        ),
                    )
                )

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
                                    x0=p_val,
                                    x1=p_val,
                                    y0=idx - 0.36,
                                    y1=idx + 0.36,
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

                fig_cat = style_fig(fig_cat, height=dynamic_h)
                max_bar_x = cat_summary["Avg_Amount"].max() if not cat_summary.empty else 100
                max_prev_x = cat_summary["Prev_Avg"].max() if not cat_summary.empty else 0
                max_cat_x = max(max_bar_x, max_prev_x, 100)

                cat_title_scope = sel_mo if sel_mo else f"{selected_exp_year} • {cat_divisor} Mos"
                fig_cat.update_layout(
                    title=f"Monthly Avg Spend by Category ({cat_title_scope})",
                    xaxis_title="Monthly Avg Spend (SGD)",
                    yaxis_title="",
                    showlegend=(prev_months_count > 0),
                    legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0),
                    margin=dict(t=65, b=35, l=10, r=55),
                    xaxis=dict(tickprefix="S$", tickformat=",.0f", range=[0, max_cat_x * 1.24]),
                    yaxis=dict(autorange="reversed", automargin=True, tickfont=dict(size=11)),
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
                    [pt["y"] for pt in cat_event.selection.points]
                    if cat_event and cat_event.selection.points
                    else []
                )
                new_cat = clicked_cats[0] if clicked_cats else None
                if new_cat != st.session_state["exp_sel_cat"]:
                    st.session_state["exp_sel_cat"] = new_cat
                    st.rerun()

            with metric_col:
                if prev_months_count > 0 and yoy_lookup:
                    st.markdown(
                        f"<div style='color:#A3A3A3; font-size:0.9rem; font-weight:600; margin: 8px 0 12px 4px;'>"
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

                    pos_col, neg_col = st.columns(2)

                    with pos_col:
                        st.markdown(
                            "<div style='color:#FB7185; font-size:0.8rem; font-weight:700; margin-bottom:8px;'>"
                            "▲ Higher Spend (Most → Least)"
                            "</div>",
                            unsafe_allow_html=True,
                        )
                        for c_name, pct_val, label_str, c_avg, p_avg in pos_items:
                            txt_col, bg_col = get_yoy_style(pct_val, label_str)
                            st.markdown(
                                f"""
                                <div title="{selected_exp_year}: S${c_avg:,.0f}/mo vs {selected_exp_year-1}: S${p_avg:,.0f}/mo" style="
                                    background-color: #121212;
                                    border: 1px solid #2A2A2A;
                                    border-radius: 8px;
                                    padding: 8px 10px;
                                    margin-bottom: 8px;
                                    display: flex;
                                    justify-content: space-between;
                                    align-items: center;
                                ">
                                    <div style="overflow: hidden; padding-right: 6px;">
                                        <div style="color: #F5F5F5; font-size: 0.82rem; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">
                                            {c_name}
                                        </div>
                                        <div style="color: #A3A3A3; font-size: 0.72rem;">
                                            S${c_avg:,.0f}/mo
                                        </div>
                                    </div>
                                    <div style="
                                        background-color: {bg_col};
                                        color: {txt_col};
                                        border-radius: 5px;
                                        padding: 3px 8px;
                                        font-size: 0.78rem;
                                        font-weight: 700;
                                        white-space: nowrap;
                                    ">
                                        ▲ {label_str}
                                    </div>
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )
                    with neg_col:
                        st.markdown(
                            "<div style='color:#4ADE80; font-size:0.8rem; font-weight:700; margin-bottom:8px;'>"
                            "▼ Lower Spend (Most → Least)"
                            "</div>",
                            unsafe_allow_html=True,
                        )
                        for c_name, pct_val, label_str, c_avg, p_avg in neg_items:
                            txt_col, bg_col = get_yoy_style(pct_val, label_str)
                            st.markdown(
                                f"""
                                <div title="{selected_exp_year}: S${c_avg:,.0f}/mo vs {selected_exp_year-1}: S${p_avg:,.0f}/mo" style="
                                    background-color: #121212;
                                    border: 1px solid #2A2A2A;
                                    border-radius: 8px;
                                    padding: 8px 10px;
                                    margin-bottom: 8px;
                                    display: flex;
                                    justify-content: space-between;
                                    align-items: center;
                                ">
                                    <div style="overflow: hidden; padding-right: 6px;">
                                        <div style="color: #F5F5F5; font-size: 0.82rem; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">
                                            {c_name}
                                        </div>
                                        <div style="color: #A3A3A3; font-size: 0.72rem;">
                                            S${c_avg:,.0f}/mo
                                        </div>
                                    </div>
                                    <div style="
                                        background-color: {bg_col};
                                        color: {txt_col};
                                        border-radius: 5px;
                                        padding: 3px 8px;
                                        font-size: 0.78rem;
                                        font-weight: 700;
                                        white-space: nowrap;
                                    ">
                                        ▼ {label_str}
                                    </div>
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )
                else:
                    st.info(f"No {selected_exp_year - 1} expense data available to calculate category % change.")

elif active_page == "🏦  CPF":
    if cpf_breakdown_df.empty and cpf_cum_df.empty:
        st.warning("No CPF data found in data/processed/summary.csv or grouped_monthly.csv.")
    else:
        cpf_df = cpf_breakdown_df.copy()
        cpf_df["Code"] = cpf_df["Code"].astype(str).str.strip().str.upper()
        cpf_df["Account_Type"] = cpf_df["Account_Type"].astype(str).str.strip().str.upper()
        cpf_df["Amount"] = pd.to_numeric(cpf_df["Amount"], errors="coerce").fillna(0.0)
        cpf_df["Year"] = cpf_df["month_year"].dt.year.astype(int)

        cpf_years = sorted(cpf_df["Year"].unique(), reverse=True)
        this_year = pd.Timestamp.today().year
        default_cpf_idx = cpf_years.index(this_year) if this_year in cpf_years else 0

        cpf_head_col, cpf_yr_col = st.columns([3, 1])
        with cpf_head_col:
            st.subheader("CPF Breakdown & Activity")
        with cpf_yr_col:
            selected_cpf_year = st.selectbox(
                "CPF Year",
                options=cpf_years,
                index=default_cpf_idx,
                key="cpf_year_select",
            )

        # ==========================================
        # ROW 1: CPF Balance Stacked Bar Chart (Left) + Unified CON Donut & Metrics (Right)
        # ==========================================
        top_cpf_left, top_cpf_right = st.columns([1.75, 1.0])

        with top_cpf_left:
            if not cpf_cum_df.empty:
                cpf_cum_df["Account_Type"] = cpf_cum_df["Account_Type"].astype(str).str.strip().str.upper()
                latest_cpf_date = cpf_cum_df["month_year"].max()

                yr_cpf_cum = cpf_cum_df[cpf_cum_df["month_year"].dt.year == selected_cpf_year].copy()
                yr_cpf_cum["Month_Label"] = yr_cpf_cum["month_year"].dt.strftime("%b %Y")

                if not yr_cpf_cum.empty:
                    yr_cpf_cum["Seg_Label"] = yr_cpf_cum.apply(
                        lambda r: f"S${r['Cumulative_Amount']:,.0f}"
                        if r["month_year"] == latest_cpf_date
                        else "",
                        axis=1,
                    )

                    fig_cpf_stack = px.bar(
                        yr_cpf_cum,
                        x="Month_Label",
                        y="Cumulative_Amount",
                        color="Account_Type",
                        barmode="stack",
                        text="Seg_Label",
                        title=f"CPF Balance ({selected_cpf_year})",
                        labels={"Month_Label": "Month", "Cumulative_Amount": "Cumulative Balance (SGD)", "Account_Type": ""},
                        color_discrete_map={
                            "OA": "#1DB954",
                            "MA": "#38BDF8",
                            "SA": "#FB7185",
                        },
                        category_orders={"Account_Type": ["OA", "MA", "SA"]},
                    )
                    fig_cpf_stack.update_traces(
                        textposition="inside",
                        insidetextanchor="middle",
                        textfont=dict(color="#121212", size=11, family="sans-serif", weight="bold"),
                        hovertemplate="%{x} • %{fullData.name}: S$%{y:,.0f}<extra></extra>",
                    )

                    yr_cpf_totals = (
                        yr_cpf_cum.groupby("Month_Label", sort=False, as_index=False)["Cumulative_Amount"]
                        .sum()
                    )
                    fig_cpf_stack.add_trace(
                        go.Scatter(
                            x=yr_cpf_totals["Month_Label"],
                            y=yr_cpf_totals["Cumulative_Amount"],
                            mode="text",
                            text=yr_cpf_totals["Cumulative_Amount"].apply(lambda v: f"S${v:,.0f}"),
                            textposition="top center",
                            cliponaxis=False,
                            textfont=dict(color="#F5F5F5", size=11, family="sans-serif"),
                            showlegend=False,
                            hoverinfo="skip",
                        )
                    )

                    fig_cpf_stack = style_fig(fig_cpf_stack, height=415)
                    max_cpf_y = yr_cpf_totals["Cumulative_Amount"].max() if not yr_cpf_totals.empty else 100
                    fig_cpf_stack.update_layout(
                        xaxis_title="Month",
                        yaxis_title="Cumulative Balance (SGD)",
                        legend_title_text="",
                        margin=dict(t=75, b=30, l=15, r=20),
                        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0),
                        yaxis=dict(tickprefix="S$", tickformat=",.0f", range=[0, max_cpf_y * 1.18]),
                    )
                    st.plotly_chart(fig_cpf_stack, use_container_width=True, config={"displayModeBar": False})
                else:
                    st.info(f"No cumulative CPF records found for {selected_cpf_year}.")

        with top_cpf_right:
            con_df = cpf_df[
                (cpf_df["Code"] == "CON") & (cpf_df["Year"] == selected_cpf_year)
            ]
            con_summary = (
                con_df.groupby("Account_Type", as_index=False)["Amount"]
                .sum()
            )
            con_summary = con_summary[con_summary["Amount"] > 0]

            if not con_summary.empty:
                total_con = con_summary["Amount"].sum()
                acc_colors = {
                    "OA": "#1DB954",
                    "MA": "#38BDF8",
                    "SA": "#FB7185",
                }
                acc_amounts = dict(zip(con_summary["Account_Type"], con_summary["Amount"]))

                with st.container():
                    fig_con_pie = px.pie(
                        con_summary,
                        names="Account_Type",
                        values="Amount",
                        hole=0.55,
                        title=f"CPF Contributions ({selected_cpf_year})",
                        color="Account_Type",
                        color_discrete_map=acc_colors,
                    )
                    fig_con_pie.update_traces(
                        textinfo="none",
                        marker=dict(line=dict(color="#181818", width=2)),
                        hovertemplate="%{label}: S$%{value:,.0f} (%{percent})<extra></extra>",
                    )
                    fig_con_pie = style_fig(fig_con_pie, height=285)
                    fig_con_pie.update_layout(
                        showlegend=False,
                        margin=dict(t=55, b=10, l=20, r=20),
                        annotations=[
                            dict(
                                text=f"<b>S${total_con:,.0f}</b><br><span style='font-size:11px;color:#A3A3A3;'>Total CON</span>",
                                x=0.5,
                                y=0.5,
                                font=dict(size=16, color="#F5F5F5"),
                                showarrow=False,
                            )
                        ],
                    )
                    st.plotly_chart(fig_con_pie, use_container_width=True, config={"displayModeBar": False})

                    m_cols = st.columns(3)
                    for idx, acc in enumerate(["OA", "MA", "SA"]):
                        amt = acc_amounts.get(acc, 0.0)
                        pct = (amt / total_con * 100) if total_con > 0 else 0.0
                        dot_c = acc_colors[acc]
                        with m_cols[idx]:
                            st.markdown(
                                f"""
                                <div style="
                                    background-color: #121212;
                                    border: 1px solid #2A2A2A;
                                    border-top: 3px solid {dot_c};
                                    border-radius: 8px;
                                    padding: 8px 10px;
                                    text-align: center;
                                ">
                                    <div style="color: #A3A3A3; font-size: 0.78rem; font-weight: 700;">
                                        {acc}
                                    </div>
                                    <div style="color: #F5F5F5; font-size: 0.98rem; font-weight: 800; margin: 2px 0;">
                                        S${amt:,.0f}
                                    </div>
                                    <div style="color: {dot_c}; font-size: 0.75rem; font-weight: 600;">
                                        {pct:.1f}%
                                    </div>
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )
            else:
                st.info(f"No CON contribution records found for {selected_cpf_year}.")

        st.write("")

        # ==========================================
        # ROW 2: Annual CPF Movements by Code Table (Excluding CON & BAL)
        # ==========================================
        st.markdown(
            "<div style='color:#F5F5F5; font-size:1.1rem; font-weight:700; margin: 4px 0 10px 2px;'>"
            "Annual CPF Movements"
            "</div>",
            unsafe_allow_html=True,
        )

        other_codes_df = cpf_df[~cpf_df["Code"].isin(["CON", "BAL"])].copy()
        if not other_codes_df.empty:
            code_pivot = (
                other_codes_df.pivot_table(
                    index="Code",
                    columns="Year",
                    values="Amount",
                    aggfunc="sum",
                    fill_value=0.0,
                )
            )
            year_cols = sorted(code_pivot.columns.tolist())
            code_pivot = code_pivot[year_cols]
            code_pivot["Total"] = code_pivot.sum(axis=1)

            def fmt_sgd_cell(v):
                if v == 0:
                    return "—"
                return f"S${v:,.0f}" if v > 0 else f"-S${abs(v):,.0f}"

            formatted_pivot = code_pivot.map(fmt_sgd_cell)
            formatted_pivot.columns = [str(c) for c in formatted_pivot.columns]
            formatted_pivot.index.name = "CPF Code"

            st.dataframe(formatted_pivot, use_container_width=True)
        else:
            st.info("No non-CON / non-BAL CPF transactions recorded.")



