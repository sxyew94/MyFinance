import glob
import io
import json
import os
import re
import gspread
import numpy as np
import pandas as pd
import yfinance as yf
import requests
from google.oauth2.service_account import Credentials

# ==========================================
# 1. Authenticate & Load All Google Sheet Tabs
# ==========================================
SCOPES = ["https://www.googleapis.com/auth/spreadsheets.readonly"]
SHEET_ID = "17B8So56dDcPufRE9P7P5uqAkh13Ts0qsFB2DQJo9qUo"

gcp_key_path = os.getenv("GCP_KEY_PATH", "gcp_key.json")
gcp_sa_key_json = os.getenv("GC_SA_KEYS")

if os.path.exists(gcp_key_path):
    creds = Credentials.from_service_account_file(gcp_key_path, scopes=SCOPES)
elif gcp_sa_key_json:
    creds = Credentials.from_service_account_info(json.loads(gcp_sa_key_json), scopes=SCOPES)
else:
    raise FileNotFoundError("Set GC_SA_KEYS in GitHub Secrets or place gcp_key.json locally.")

gc = gspread.authorize(creds)
spreadsheet = gc.open_by_key(SHEET_ID)

sheets_dict = {}
for ws in spreadsheet.worksheets():
    raw_rows = ws.get_all_values()
    if len(raw_rows) > 1:
        var_name = re.sub(r"\W+", "_", ws.title.strip().lower()).strip("_")
        if var_name[0].isdigit():
            var_name = f"tab_{var_name}"

        df = pd.DataFrame(raw_rows[1:], columns=raw_rows[0])
        sheets_dict[var_name] = df
        globals()[var_name] = df  # Creates a DataFrame named after each tab
        print(f"Loaded Google Sheet tab '{ws.title}' as `{var_name}` (Shape: {df.shape})")

# Keep investment_summary alias so existing downstream code continues working
investment_summary = sheets_dict.get("investment", pd.DataFrame())


def natural_key(path: str):
    return [int(s) if s.isdigit() else s.lower() for s in re.split(r"(\d+)", os.path.basename(path))]


def load_latest_file(keyword: str, sheet_name: str | int | None = 0) -> pd.DataFrame:
    files = sorted(
        (
            f for f in glob.glob(f"*{keyword}*")
            if os.path.isfile(f) and not os.path.basename(f).startswith("~$")
        ),
        key=natural_key,
    )
    if not files:
        raise FileNotFoundError(f"No file containing '{keyword}' found in the main folder.")

    latest_file = files[-1]
    print(f"Loading ({keyword}): {latest_file}")

    if latest_file.lower().endswith(".csv"):
        return pd.read_csv(latest_file, encoding="utf-8-sig")
    return pd.read_excel(latest_file, sheet_name=sheet_name, engine="openpyxl")

# ==========================================
# 2. Load CPF Files
# ==========================================
import glob
import os
import re
import pandas as pd
import pdfplumber

# 1. Find all PDF files in the main folder (case-insensitive)
pdf_files = sorted(
    f for f in glob.glob("*")
    if os.path.isfile(f) and f.lower().endswith(".pdf")
)
print(f"Found {len(pdf_files)} PDF file(s) in the main folder.")

def parse_year_from_filename(name_str: str) -> str:
    year_match = re.search(r"\b(20\d{2})\b", name_str)
    return year_match.group(1) if year_match else "2026"

parsed_records = []

# 2. Parse raw text lines line-by-line
for file_path in pdf_files:
    file_name = os.path.basename(file_path)
    file_year = parse_year_from_filename(file_name)
    scanning_started = False

    with pdfplumber.open(file_path) as pdf:
        for page_idx, page in enumerate(pdf.pages, start=1):
            text_content = page.extract_text() or ""
            lines = text_content.split("\n")

            for line in lines:
                line_clean = line.strip()

                if "cpf transactions" in line_clean.lower() or "transaction history" in line_clean.lower():
                    scanning_started = True
                    continue

                if scanning_started:
                    match_txn = re.search(r"^(\d{2}\s+[A-Za-z]{3}(?:\s+\d{4})?)\s+([A-Z]{3})\b(.*)", line_clean)

                    if match_txn:
                        raw_date = match_txn.group(1).strip()
                        code = match_txn.group(2).strip()
                        rest_of_line = match_txn.group(3).strip()

                        if not re.search(r"\b20\d{2}\b", raw_date):
                            raw_date = f"{raw_date} {file_year}"

                        money_vals = [
                            val.replace("$", "").replace(",", "")
                            for val in re.findall(r"(-?\$?-?\d[\d,]*\.\d{2})", rest_of_line)
                        ]

                        oa, sa, ma = "0.00", "0.00", "0.00"

                        if len(money_vals) >= 3:
                            oa, sa, ma = money_vals[0], money_vals[1], money_vals[2]
                        elif len(money_vals) == 1:
                            val = money_vals[0]
                            if code in ["MSL", "PMI", "HSE"]:
                                ma = val
                            elif code in ["INV", "RFD", "DPS", "INT"]:
                                if "medisave" in rest_of_line.lower():
                                    ma = val
                                elif "special" in rest_of_line.lower():
                                    sa = val
                                else:
                                    oa = val
                            else:
                                oa = val
                        elif len(money_vals) == 2:
                            oa, sa = money_vals[0], money_vals[1]

                        parsed_records.append([raw_date, code, oa, sa, ma])

# 3. Create DataFrame, sort chronologically, and save to data/processed/
if parsed_records:
    cpf_df = pd.DataFrame(parsed_records, columns=["Date", "Code", "OA", "SA", "MA"])

    cpf_df["_sort_key"] = pd.to_datetime(cpf_df["Date"], format="%d %b %Y", errors="coerce")
    cpf_df = cpf_df.sort_values(by="_sort_key", ascending=True).reset_index(drop=True)

    # Keep only the earliest BAL row in history
    is_global_bal = cpf_df["Code"] == "BAL"
    cpf_df = cpf_df[~(is_global_bal & (is_global_bal.cumsum() > 1))].reset_index(drop=True)

    # Convert to numeric and compute running OA, SA, MA, and Total CPF balances
    for col in ["OA", "SA", "MA"]:
        cpf_df[col] = pd.to_numeric(cpf_df[col], errors="coerce").fillna(0.0)

    cpf_df["OA_Balance"] = cpf_df["OA"].cumsum()
    cpf_df["SA_Balance"] = cpf_df["SA"].cumsum()
    cpf_df["MA_Balance"] = cpf_df["MA"].cumsum()
    cpf_df["Total_CPF"] = cpf_df[["OA_Balance", "SA_Balance", "MA_Balance"]].sum(axis=1)

    cpf_df = cpf_df.drop(columns=["_sort_key"])

    os.makedirs("data/processed", exist_ok=True)
    output_csv_path = "data/processed/parsed_cpf_transactions.csv"
    cpf_df.to_csv(output_csv_path, index=False)
    print(f"Saved {output_csv_path} ({cpf_df.shape})")
    print(cpf_df.tail())
else:
    print("No CPF transaction rows were captured from the PDFs in the main folder.")
melted_cpf_df = cpf_df.melt(
    id_vars=['Date', 'Code'],
    value_vars=['OA', 'SA', 'MA'],
    var_name='Account_Type',
    value_name='Amount'
)
# 1. Clean and convert the 'Amount' column to numeric floats
melted_cpf_df["Amount"] = pd.to_numeric(
    melted_cpf_df["Amount"].astype(str).str.replace(r'[^\d\.-]', '', regex=True),
    errors='coerce'
).fillna(0.0)

# 2. Convert the 'Date' column to true datetime objects and normalize to the first of each month
melted_cpf_df["Month_Year"] = pd.to_datetime(melted_cpf_df["Date"], format='mixed', errors='coerce').dt.to_period('M').dt.to_timestamp()

# 3. Group by Month_Year, Code, and Account_Type, then sum the Amount
summary_df = melted_cpf_df.groupby(
    ["Month_Year", "Code", "Account_Type"],
    as_index=False
)["Amount"].sum()

# 4. Format Month_Year back to a standard string date format (e.g., YYYY-MM-DD or YYYY-MM)
summary_df["Month_Year"] = summary_df["Month_Year"].dt.strftime('%Y-%m-%d')

# 5. Sort chronologically and reset index
summary_df = summary_df.sort_values(by=["Month_Year", "Code", "Account_Type"]).reset_index(drop=True)

# 1. Ensure we am working on a clean copy of the INV rows from your melted dataframe
inv_rows_df = melted_cpf_df[melted_cpf_df["Code"].str.strip() == "INV"].copy()

# 2. Clean and convert the 'Amount' column to numeric floats for mathematical operations
inv_rows_df["Amount"] = pd.to_numeric(
    inv_rows_df["Amount"].astype(str).str.replace(r'[^\d\.-]', '', regex=True),
    errors='coerce'
).fillna(0.0)

# Multiply the amount by -1 first
inv_rows_df["Amount"] = inv_rows_df["Amount"] * -1

# 3. Clean up any stray parenthetical artifacts in Month_Year strings
inv_rows_df["Month_Year"] = inv_rows_df["Month_Year"].astype(str).str.replace(r'[^\d\.-]', '', regex=True)

# Parse clean strings into true Datetime metrics and arrange chronologically (oldest to newest)
inv_rows_df["Month_Year"] = pd.to_datetime(inv_rows_df["Month_Year"], errors='coerce')
inv_rows_df = inv_rows_df.sort_values(by="Month_Year", ascending=True).reset_index(drop=True)

# 4. Calculate the cumulative running total column (remains numeric float)
inv_rows_df["Cumulative_Amount"] = inv_rows_df["Amount"].cumsum()

# Format Date column back to display cleanly as YYYY-MM-DD
inv_rows_df["Month_Year"] = inv_rows_df["Month_Year"].dt.strftime('%Y-%m-%d')

# Ensure 'Amount' is numeric
melted_cpf_df['Amount'] = pd.to_numeric(melted_cpf_df['Amount'], errors='coerce').fillna(0)

# Ensure 'Month_Year' is datetime and sort chronologically
melted_cpf_df['Month_Year'] = pd.to_datetime(melted_cpf_df['Month_Year'])
melted_cpf_df = melted_cpf_df.sort_values('Month_Year')

# Group by Month_Year and Account_Type without pivoting wide
grouped_monthly = (
    melted_cpf_df.groupby(['Month_Year', 'Account_Type'], as_index=False)['Amount']
    .sum()
)

# Calculate cumulative sum month-over-month independently for each Account_Type
grouped_monthly['Cumulative_Amount'] = grouped_monthly.groupby('Account_Type')['Amount'].cumsum()

# Convert Month_Year back to standard date format for BigQuery
grouped_monthly['Month_Year'] = grouped_monthly['Month_Year'].dt.date
# Preview the wide cumulative table
print(grouped_monthly)

# ==========================================
# 3. Merge Files
# ==========================================
# 1. Clean numeric columns on investment_summary first
num_cols = [c for c in investment_summary.columns if c not in ["month_year", "Brokers"]]
for col in num_cols:
    investment_summary[col] = (
        pd.to_numeric(
            investment_summary[col].astype(str).str.replace(r"[^\d\.-]", "", regex=True),
            errors="coerce",
        )
        .fillna(0.0)
    )

# 2. Normalize month_year to YYYY-MM-01 and sort oldest -> newest for .shift() & .cumprod()
investment_summary["month_year"] = (
    pd.to_datetime(investment_summary["month_year"].astype(str).str.strip(), format="mixed", errors="coerce")
    .dt.to_period("M")
    .dt.to_timestamp()
)
investment_summary = investment_summary.sort_values(["Brokers", "month_year"], ascending=True).reset_index(drop=True)

# 3. Build monthly_investment_summary (summed across brokers, sorted latest first)
monthly_investment_summary = (
    investment_summary.drop(columns=["Brokers"], errors="ignore")
    .groupby("month_year", as_index=False)
    .sum()
    .sort_values("month_year", ascending=False)
    .reset_index(drop=True)
)

# 4. Shift ending_total_assets within Broker group
investment_summary["previous_month_assets"] = (
    investment_summary.groupby("Brokers")["ending_total_assets"]
    .shift(1)
    .fillna(0.0)
)

# 5. Handle initial row deposits for previous_month_assets
first_row_indices = investment_summary.groupby("Brokers").head(1).index
investment_summary.loc[first_row_indices, "previous_month_assets"] = (
    investment_summary.loc[first_row_indices, "Deposit(SGD)"]
)

# 6. P&L Calculations
full_pnl = (
    investment_summary["ending_total_assets"]
    - investment_summary["previous_month_assets"]
    - investment_summary["Deposit(SGD)"]
    + investment_summary["Withdraw(SGD)"]
)

first_row_pnl = (
    investment_summary["ending_total_assets"]
    - investment_summary["previous_month_assets"]
)

investment_summary["P&L"] = np.where(
    investment_summary.index.isin(first_row_indices), first_row_pnl, full_pnl
)

investment_summary["P&L(percent)"] = np.where(
    investment_summary["previous_month_assets"] != 0,
    investment_summary["P&L"] / investment_summary["previous_month_assets"],
    0.0,
)

# 7. Cumulative Returns (time-weighted returns)
investment_summary["Cumulative_R"] = (
    1 + investment_summary["P&L(percent)"]
).groupby(investment_summary["Brokers"]).cumprod() - 1

# 8. Clean up column names for BigQuery / CSV compatibility
investment_summary.columns = (
    investment_summary.columns.str.replace(r"[&%()\- ]", "_", regex=True)
    .str.replace(r"_{2,}", "_", regex=True)
    .str.strip("_")
)

# 1. Clean up existing columns, normalize datetime resolution, and sort cleanly ONCE
if 'S&P' in investment_summary.columns:
    investment_summary = investment_summary.drop(columns=['S&P'])
investment_summary['month_year'] = pd.to_datetime(investment_summary['month_year']).astype('datetime64[ns]')
investment_summary = investment_summary.sort_values('month_year').reset_index(drop=True)

# 2. Extract accurate date ranges
start_date = investment_summary['month_year'].min().strftime('%Y-%m-%d')
end_date = (investment_summary['month_year'].max() + pd.Timedelta(days=1)).strftime('%Y-%m-%d')

# 3. Fetch S&P 500 historical data
sp500_data = yf.download('^GSPC', start=start_date, end=end_date)[['Close']].reset_index()

if isinstance(sp500_data.columns, pd.MultiIndex):
    sp500_data.columns = sp500_data.columns.get_level_values(0)

sp500_data.rename(columns={'Date': 'month_year', 'Close': 'S&P'}, inplace=True)
sp500_data['month_year'] = pd.to_datetime(sp500_data['month_year']).astype('datetime64[ns]')
sp500_data = sp500_data.sort_values('month_year').reset_index(drop=True)

# Calculate S&P Returns on the isolated index data BEFORE merging
sp500_data['previous month s&p'] = sp500_data['S&P'].shift(1)
sp500_data['S&P(percent)'] = (sp500_data['S&P'] - sp500_data['previous month s&p']) / sp500_data['previous month s&p']
sp500_data['SP500_Cumulative_R'] = (1 + sp500_data['S&P(percent)'].fillna(0)).cumprod() - 1

# 4. Fetch historical Fear & Greed data from Alternative.me API
url = "https://api.alternative.me/fng/?limit=0"
response = requests.get(url).json()

fg_df = pd.DataFrame(response['data'])
fg_df['month_year'] = pd.to_datetime(fg_df['timestamp'].astype(int), unit='s').astype('datetime64[ns]')
fg_df['Fear_and_Greed_Index'] = fg_df['value'].astype(float)
fg_df = fg_df.sort_values('month_year').reset_index(drop=True)

# 5. Merge S&P data columns back into investment_summary
investment_summary = pd.merge_asof(
    investment_summary,
    sp500_data,
    on='month_year',
    direction='backward'
)

# 6. Merge Fear & Greed data columns onto investment_summary
investment_summary = pd.merge_asof(
    investment_summary,
    fg_df[['month_year', 'Fear_and_Greed_Index']],
    on='month_year',
    direction='backward'
)

investment_summary.columns = (
    investment_summary.columns
    .str.replace(r'[&%()\- ]', '_', regex=True)
    .str.replace(r'_{2,}', '_', regex=True)
    .str.strip('_')
)

print(investment_summary.head())

expense_df = expense.copy()

# 1. Clean Amount column to numeric floats
expense_df["Amount"] = (
    pd.to_numeric(
        expense_df["Amount"].astype(str).str.replace(r"[^\d\.-]", "", regex=True),
        errors="coerce",
    )
    .fillna(0.0)
)

# 2. Parse MM-DD-YYYY dates into month_year (e.g., 02-01-2023 -> 2023-02-01)
expense_df["Date"] = pd.to_datetime(expense_df["Date"], format="%m-%d-%Y", errors="coerce")
expense_df["month_year"] = expense_df["Date"].dt.to_period("M").dt.to_timestamp()

# 3. Sum Amount by month_year and sort from latest date first
monthly_expense = (
    expense_df.groupby("month_year", as_index=False)["Amount"]
    .sum()
    .rename(columns={"Amount": "Total_Expense"})
    .sort_values("month_year", ascending=False)
    .reset_index(drop=True)
)

print(monthly_expense.head())
