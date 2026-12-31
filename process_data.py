import glob
import io
import json
import os
import re
import pdfplumber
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
os.makedirs("data/processed", exist_ok=True)

# Export all loaded Google Sheet tabs as CSVs
for tab_name, tab_df in sheets_dict.items():
    tab_df.to_csv(f"data/processed/gsheet_{tab_name}.csv", index=False)

print(f"Saved all processed files and {len(sheets_dict)} Google Sheet tabs to data/processed/")

# ==========================================
# 2. Load CPF Files
# ==========================================
# 1. Scan the main folder of the GitHub repository for PDF files
pdf_files = sorted(
    f for f in glob.glob("*")
    if os.path.isfile(f) and f.lower().endswith(".pdf")
)
print(f"Found {len(pdf_files)} PDF file(s) in the main folder.")

parsed_records = []

# Helper to look for a 4-digit year inside the filename string
def parse_year_from_filename(name_str: str) -> str:
    year_match = re.search(r'\b(20\d{2})\b', name_str)
    if year_match:
        return year_match.group(1)
    return "2026"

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

                # Check for transaction section headings
                if "cpf transactions" in line_clean.lower() or "transaction history" in line_clean.lower():
                    scanning_started = True
                    continue

                if scanning_started:
                    # Dynamically capture any 3-letter uppercase code (e.g., CON, INV, HSE, BAL)
                    match_txn = re.search(r'^(\d{2}\s+[A-Za-z]{3}(?:\s+\d{4})?)\s+([A-Z]{3})\b(.*)', line_clean)

                    if match_txn:
                        raw_date = match_txn.group(1).strip()
                        code = match_txn.group(2).strip()
                        rest_of_line = match_txn.group(3).strip()

                        if not re.search(r'\b20\d{2}\b', raw_date):
                            raw_date = f"{raw_date} {file_year}"

                        # Extract raw numerical dollar value blocks including leading negatives
                        money_vals = re.findall(r'(-?\$?-?\d[\d,]*\.\d{2})', rest_of_line)

                        # Clean up formatting strings immediately to match clean floats
                        money_vals = [val.replace("$", "").replace(",", "") for val in money_vals]

                        # Default columns to zero strings
                        oa, sa, ma = "0.00", "0.00", "0.00"

                        # Explicitly unpack and distribute list values
                        if len(money_vals) >= 3:
                            oa = money_vals[0]
                            sa = money_vals[1]
                            ma = money_vals[2]
                        elif len(money_vals) == 1:
                            val = money_vals[0]
                            # Contextual routing for rows that contain only a single balance movement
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
                            oa = money_vals[0]
                            sa = money_vals[1]

                        parsed_records.append([raw_date, code, oa, sa, ma, file_year, file_name, page_idx])

# 3. Create DataFrame and Sort Chronologically
if parsed_records:
    headers = ["Date", "Code", "OA", "SA", "MA", "Source_File_Year", "Source_File_Name", "Page_Number"]
    cpf_df = pd.DataFrame(parsed_records, columns=headers)

    # Chronological timeline arrangement sorting (oldest -> newest)
    cpf_df["_sort_key"] = pd.to_datetime(cpf_df["Date"], format="%d %b %Y", errors='coerce')
    cpf_df = cpf_df.sort_values(by="_sort_key", ascending=True).reset_index(drop=True)

    # Global Filter: Keep only the earliest absolute BAL row in history
    is_global_bal = cpf_df["Code"] == "BAL"
    cpf_df = cpf_df[~(is_global_bal & (is_global_bal.cumsum() > 1))].reset_index(drop=True)

    # Drop sorting tracking column and metadata tags permanently
    cpf_df = cpf_df.drop(columns=["_sort_key", "Source_File_Year", "Source_File_Name", "Page_Number"], errors='ignore')

    print(f"SUCCESS! Parsed {len(cpf_df)} CPF rows into `cpf_df`.")
    print(cpf_df.tail())
else:
    cpf_df = pd.DataFrame(columns=["Date", "Code", "OA", "SA", "MA"])
    print("No structural transaction rows were captured. Verify PDF layout contents.")

melted_cpf_df = cpf_df.melt(
    id_vars=['Date', 'Code'],
    value_vars=['OA', 'SA', 'MA'],
    var_name='Account_Type',
    value_name='Amount'
)
print(melted_cpf_df)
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
print(summary_df)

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
# Export grouped_monthly to CSV
grouped_monthly.to_csv("data/processed/cpf_grouped_monthly.csv", index=False)


# ==========================================
# 3. Load Investment Files and transform
# ==========================================

# Search recursively in the GitHub repo for any CSV starting with "PL" - IB
csv_files = sorted(glob.glob("**/PL*.csv", recursive=True))

print(f"Found {len(csv_files)} PL CSV file(s): {csv_files}")

# Dictionaries to group tables by index across all files
tables_by_index = {}  # e.g., {0: [df_file1, df_file2], 1: [df_file1, df_file2]}

for file_path in csv_files:
    file_name = os.path.basename(file_path)
    print(f"Processing: {file_name}")

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()

    header_indices = []
    for idx, line in enumerate(lines):
        first_col = line.split(",")[0].strip().replace('"', "")
        if first_col == "CurrencyPrimary":
            header_indices.append(idx)

    if not header_indices:
        print(f"  --> No 'CurrencyPrimary' header found in {file_name}. Skipping.\n")
        continue

    for i in range(len(header_indices)):
        start_idx = header_indices[i]
        end_idx = header_indices[i + 1] if i + 1 < len(header_indices) else len(lines)

        table_chunk = "".join(lines[start_idx:end_idx])

        try:
            df = pd.read_csv(io.StringIO(table_chunk))
            df = df.dropna(how="all")

            # Group dataframes by table index (0 for Table 1, 1 for Table 2, etc.)
            if i not in tables_by_index:
                tables_by_index[i] = []
            tables_by_index[i].append(df)

            print(f"  --> Table {i + 1} extracted successfully (Shape: {df.shape})")
        except Exception as e:
            print(f"  --> Error parsing Table {i + 1}: {e}")

    print("-" * 50)

# Combine matching tables across all files
combined_tables = {}
for table_idx, df_list in tables_by_index.items():
    combined_df = pd.concat(df_list, ignore_index=True)
    combined_tables[f"Table_{table_idx + 1}"] = combined_df
    print(f"Combined Table {table_idx + 1} shape: {combined_df.shape}")

print("\nAll PL files successfully combined!")

# Access individual combined tables
balance_df = combined_tables['Table_1']
trading_df = combined_tables['Table_2']
div_df = combined_tables['Table_3']

# Search recursively in the GitHub repo for files starting with "STOCK_P&L" - tiger
matching_files = sorted(glob.glob("**/STOCK_P&L*", recursive=True))

if not matching_files:
    print("No files found matching the pattern 'STOCK_P&L'")
    tiger_df = pd.DataFrame()
else:
    # Pick the latest file alphabetically (e.g., by date/version in filename)
    latest_file_path_stock = matching_files[-1]
    latest_file_name_stock = os.path.basename(latest_file_path_stock)

    print(f"Latest file path: {latest_file_path_stock}")
    print(f"Latest file name: {latest_file_name_stock}")

    tiger_df = pd.read_excel(latest_file_path_stock)

# 3. Moomoo CSV files whose filename CONTAINS "History-Margin"
matching_files_moomoo = sorted(glob.glob("**/*History-Margin*", recursive=True))
moomoo_df = pd.concat(
    [pd.read_csv(f) for f in matching_files_moomoo], ignore_index=True
)
# Ensure 'realized_p_l', 'unrealized_p_l', and 'pl' are numeric
# These columns might contain string values (e.g., from ib_stock_summary_df) which prevents multiplication.
numeric_cols_to_clean = ['realized_p_l', 'unrealized_p_l', 'pl']
for col in numeric_cols_to_clean:
    if col in combined_df.columns:
        combined_df[col] = combined_df[col].astype(str).str.replace(r'[$,]', '', regex=True)
        combined_df[col] = pd.to_numeric(combined_df[col], errors='coerce').fillna(0)

# Fetch live currency rates against SGD
usd_sgd = yf.Ticker("USDSGD=X").history(period="1d")['Close'].iloc[-1]
hkd_sgd = yf.Ticker("HKDSGD=X").history(period="1d")['Close'].iloc[-1]

# 2. Define conditions based on the market column
conditions = [
    combined_df['markets'].str.upper().str.contains('US|USD', na=False),
    combined_df['markets'].str.upper().str.contains('HK|HKD', na=False),
    combined_df['markets'].str.upper().str.contains('SG|SGD', na=False)
]

choices = [
    usd_sgd,
    hkd_sgd,
    1.0
]

# 3. Create the FX rate column and calculate SGD value
combined_df['fx_rate'] = np.select(conditions, choices, default=1.0)
combined_df['realized_p_l'] = combined_df['realized_p_l'] * combined_df['fx_rate']
combined_df['unrealized_p_l'] = combined_df['unrealized_p_l'] * combined_df['fx_rate']
combined_df['pl'] = combined_df['pl'] * combined_df['fx_rate']
combined_df['stock'] = combined_df['stock'].str.strip().str.upper()

# Sector mapping lookup
SECTOR_LOOKUP = {
    # Main Tech Sector Names
    'Information Technology': 'Tech',
    'Technology': 'Tech',                           # Common alternative API naming
    'Semiconductors': 'Tech',                        # Sometimes returned as sector/industry
    'Software': 'Tech',

    # Communication
    'Communication Services': 'Communication',
    'Telecommunications': 'Communication',           # Older/alternative provider label
    'Media & Entertainment': 'Communication',

    # Consumer
    'Consumer Cyclical': 'Consumer',
    'Consumer Defensive': 'Consumer',
    'Consumer Discretionary': 'Consumer',           # Official GICS name for Cyclical
    'Consumer Staples': 'Consumer',                 # Official GICS name for Defensive

    # Financials
    'Financial Services': 'Financial',
    'Financials': 'Financial',
    'Banking': 'Financial',

    # Commodities & Energy
    'Basic Materials': 'Commodity',
    'Materials': 'Commodity',                        # Shortened GICS name
    'Energy': 'Commodity',
    'Utilities': 'Commodity'                        # Often grouped with hard assets/commodities
}

def get_stock_category(ticker):
    try:
        # Handle Gold/Commodity ETFs directly by symbol pattern
        if ticker in ['IAU', 'GLD', 'SLV', 'USO']:
            return 'Commodity'

        info = yf.Ticker(ticker).info
        sector = info.get('sector', '')
        quote_type = info.get('quoteType', '')

        # Crypto check
        if quote_type == 'CRYPTOCURRENCY' or 'Crypto' in sector or str(ticker).endswith('-USD'):
            return 'Crypto'

        # Return mapped sector or default to 'Other'
        return SECTOR_LOOKUP.get(sector, 'Other')

    except Exception:
        return 'Other'

# 1. Extract only unique tickers (dropna removes null values if any exist)
unique_stocks = combined_df['stock'].dropna().drop_duplicates().tolist()

# 2. Fetch categories ONLY for unique tickers (Fast: runs yfinance once per unique ticker)
stock_type_mapping = {ticker: get_stock_category(ticker) for ticker in unique_stocks}

# 3. Map back to the full DataFrame instantly
combined_df['stock_type'] = combined_df['stock'].map(stock_type_mapping).fillna('Other')
# 1. Create a formatted DataFrame aligned with combined_df structure
crypto_formatted = pd.DataFrame(index=crypto_pl_df.index)

# 2. Map existing crypto columns to combined_df schema
# 'Brokers' maps to 'Brokers', 'security_type', and 'stock_type'
crypto_formatted['Brokers'] = crypto_pl_df['Brokers']
crypto_formatted['security_type'] = crypto_pl_df['Brokers']
crypto_formatted['stock_type'] = crypto_pl_df['Brokers']
crypto_formatted['stock'] = crypto_pl_df['Brokers']

# 'P_L' maps to 'pl'
crypto_formatted['pl'] = crypto_pl_df['P_L']

# 3. Fill remaining combined_df columns with NaN
for col in combined_df.columns:
    if col not in crypto_formatted.columns:
        crypto_formatted[col] = np.nan

# Reorder columns to match combined_df exactly
crypto_formatted = crypto_formatted[combined_df.columns]

# 4. Concatenate into combined_df
combined_df = pd.concat([combined_df, crypto_formatted], ignore_index=True)

combined_df['option_type'] = combined_df['option_type'].map({'PUT': 'P', 'CALL': 'C'})
combined_df = combined_df.drop(columns=['fx_rate', 'total', 'order_amount'])

# ==========================================
# 3. Merge Files
# ==========================================
# 1. Clean numeric columns on raw investment_summary
num_cols = [c for c in investment_summary.columns if c not in ["month_year", "Brokers"]]
for col in num_cols:
    investment_summary[col] = (
        pd.to_numeric(
            investment_summary[col].astype(str).str.replace(r"[^\d\.-]", "", regex=True),
            errors="coerce",
        )
        .fillna(0.0)
    )

# 2. Normalize month_year to YYYY-MM-01 (disregarding day)
investment_summary["month_year"] = (
    pd.to_datetime(investment_summary["month_year"].astype(str).str.strip(), format="mixed", errors="coerce")
    .dt.to_period("M")
    .dt.to_timestamp()
    .astype("datetime64[ns]")
)

withdraw_deposit_df = div_df.copy()
withdraw_deposit_df['Type'] = np.where(withdraw_deposit_df['Amount'] > 0, 'Deposit', 'Withdraw')
withdraw_deposit_df.head()

# Clean and convert the 'Date/Time' column to 'YYYY-MM' period format
withdraw_deposit_df['Date/Time'] = withdraw_deposit_df['Date/Time'].astype(str).str.split(';').str[0]
withdraw_deposit_df['Date/Time'] = pd.to_datetime(withdraw_deposit_df['Date/Time'], format='%Y%m%d')
withdraw_deposit_df['Date/Time'] = withdraw_deposit_df['Date/Time'].dt.to_period('M') # Convert to month period

# Pivot the type column to individual Deposit and Withdraw to match investment_summary
pivot_df = withdraw_deposit_df.groupby(['Date/Time', 'CurrencyPrimary']).apply(lambda x:
    pd.Series({
        'Deposit(SGD)': x[x['Type'] == 'Deposit']['Amount'].sum(),
        'Withdraw(SGD)': -x[x['Type'] == 'Withdraw']['Amount'].sum() # Negate withdrawal amounts
    }), include_groups=False
).reset_index()

pivot_df = pivot_df.fillna(0)

monthly_pivot_df = pivot_df.groupby('Date/Time').agg({
    'Deposit(SGD)': 'sum',
    'Withdraw(SGD)': 'sum'
}).reset_index()

monthly_pivot_df = monthly_pivot_df.rename(columns={'Date/Time': 'month_year'})
# Convert 'ReportDate' to datetime objects
balance_df['ReportDate'] = pd.to_datetime(balance_df['ReportDate'], format='%Y%m%d')

# Sort by date so that the latest date (and last row) comes last
balance_df = balance_df.sort_values('ReportDate')

# Extract year and month as Period object
balance_df['YearMonth'] = balance_df['ReportDate'].dt.to_period('M')

# Drop duplicates, keeping only the last (latest) row for each month-year
balance_df = balance_df.drop_duplicates(subset=['YearMonth'], keep='last')

# Drop unnecessary columns
balance_df = balance_df.drop(columns=['CurrencyPrimary',
                                      'CashLong', 'CashShort',
                                      'TotalLong', 'TotalShort',
                                      'ReportDate'])

# Rename 'YearMonth' to 'month_year' for merging
balance_df = balance_df.rename(columns={
    'YearMonth': 'month_year',
    'Cash': 'ending_cash_balance',
    'Total': 'ending_total_assets'
})

# Merge monthly_pivot_df and balance_df on 'month_year'
merged_ib_account_df = pd.merge(monthly_pivot_df, balance_df, on='month_year', how='outer')

merged_ib_account_df['Brokers'] = 'IB'
investment_summary = pd.concat([investment_summary, merged_ib_account_df], ignore_index=True)

# 1. Convert everything to string first, then parse mixed date formats
investment_summary["month_year"] = (
    pd.to_datetime(investment_summary["month_year"].astype(str), format="mixed")
    + pd.offsets.MonthEnd(0)
)

# 2. Convert relevant columns to numeric, handling commas
numeric_cols = ["ending_total_assets", "Deposit(SGD)", "Withdraw(SGD)"]
for col in numeric_cols:
  if col in investment_summary.columns:
    investment_summary[col] = pd.to_numeric(
        investment_summary[col]
        .astype(str)
        .str.replace(",", "", regex=False),
        errors="coerce",
    ).fillna(0)

# 3. Chronological sorting by datetime and Broker
investment_summary = investment_summary.sort_values(by=["month_year", "Brokers"])

# 4. Shift ending_total_assets within Broker group
investment_summary["previous_month_assets"] = (
    investment_summary.groupby("Brokers")["ending_total_assets"]
    .shift(1)
    .fillna(0)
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
    0,
)

# 7. Cumulative Returns (time weight returns)
investment_summary["Cumulative_R"] = (
    1 + investment_summary["P&L(percent)"]
).groupby(investment_summary["Brokers"]).cumprod() - 1

# 8. Clean up column names for BigQuery compatibility
investment_summary.columns = (
    investment_summary.columns.str.replace(r"[&%()\- ]", "_", regex=True)
    .str.replace(r"_{2,}", "_", regex=True)
    .str.strip("_")
)

# 1. Define target columns
selected_columns = [
    'Deposit_SGD', 'Withdraw_SGD', 'ending_total_assets',
    'previous_month_assets', 'P_L', 'ending_cash_balance'
]

# 2. Clean non-numeric characters and coerce to float
for col in selected_columns:
    if col in investment_summary.columns:
        investment_summary[col] = (
            investment_summary[col]
            .astype(str)
            .str.replace(',', '', regex=False)
        )
        investment_summary[col] = pd.to_numeric(investment_summary[col], errors='coerce').fillna(0)

# 3. Group by month_year on combined_summary
combined_summary = investment_summary.groupby('month_year', as_index=False)[selected_columns].sum()

# 4. Calculate total monthly return (%) on aggregated totals
combined_summary['Total_Return(%)'] = np.where(
    combined_summary['previous_month_assets'] != 0,
    (combined_summary['P_L'] / combined_summary['previous_month_assets']),
    0
)

combined_summary['Cumulative_R_total'] = (1 + (combined_summary['Total_Return(%)'])).cumprod() - 1

# 1. Clean up existing columns and sort cleanly ONCE
if 'S&P' in combined_summary.columns:
    combined_summary = combined_summary.drop(columns=['S&P'])
combined_summary['month_year'] = pd.to_datetime(combined_summary['month_year'])
combined_summary = combined_summary.sort_values('month_year')

# 2. Extract accurate date ranges
start_date = combined_summary['month_year'].min().strftime('%Y-%m-%d')
end_date = (combined_summary['month_year'].max() + pd.Timedelta(days=1)).strftime('%Y-%m-%d')

# 3. Fetch S&P 500 historical data
sp500_data = yf.download('^GSPC', start=start_date, end=end_date)[['Close']].reset_index()

if isinstance(sp500_data.columns, pd.MultiIndex):
    sp500_data.columns = sp500_data.columns.get_level_values(0)

sp500_data.rename(columns={'Date': 'month_year', 'Close': 'S&P'}, inplace=True)
sp500_data['month_year'] = pd.to_datetime(sp500_data['month_year'])
sp500_data = sp500_data.sort_values('month_year')

# 🔥 FIX: Calculate S&P Returns on the isolated index data BEFORE merging.
# This prevents different brokers from mixing up your chronological shifts!
sp500_data['previous month s&p'] = sp500_data['S&P'].shift(1)
sp500_data['S&P(percent)'] = (sp500_data['S&P'] - sp500_data['previous month s&p']) / sp500_data['previous month s&p']
sp500_data['SP500_Cumulative_R'] = (1 + sp500_data['S&P(percent)'].fillna(0)).cumprod() - 1

# 4. Fetch historical Fear & Greed data from Alternative.me API
url = "https://api.alternative.me/fng/?limit=0"
response = requests.get(url).json()

fg_df = pd.DataFrame(response['data'])
fg_df['month_year'] = pd.to_datetime(fg_df['timestamp'].astype(int), unit='s')
fg_df['Fear_and_Greed_Index'] = fg_df['value'].astype(float)
fg_df = fg_df.sort_values('month_year').reset_index(drop=True)

# 5. Merge S&P data columns back into your main multi-broker summary dataframe
combined_summary = pd.merge_asof(
    combined_summary,
    sp500_data,
    on='month_year',
    direction='backward'
)

# 6. Merge Fear & Greed data columns onto your summary dataframe
combined_summary = pd.merge_asof(
    combined_summary,
    fg_df[['month_year', 'Fear_and_Greed_Index']],
    on='month_year',
    direction='backward'
)

combined_summary.columns = (
    combined_summary.columns
    .str.replace(r'[&%()\- ]', '_', regex=True) # Replace special characters with _
    .str.replace(r'_{2,}', '_', regex=True)     # Clean up any double underscores __
    .str.strip('_')                            # Strip leading/trailing underscores
)

monthly_investment_summary = combined_summary.sort_values("month_year", ascending=False).reset_index(drop=True)
print(monthly_investment_summary.head())

# drop those which transactions were cancelled.
moomoo_df = moomoo_df[moomoo_df['Status'] != 'Cancelled']
# keep relevant columns
relevant_columns = ['Side', 'Symbol', 'Name', 'Order Price', 'Order Qty', 'Order Amount', 'Markets', 'Fill Time', 'Total']
moomoo_df = moomoo_df[relevant_columns]
moomoo_df.columns = moomoo_df.columns.str.lower()

# extract the stock ticker from symbol
moomoo_df["stock"] = np.where(
  moomoo_df["symbol"].astype(str).str.match(r"^\d+$"),   # pure digits (HK stocks)
  moomoo_df["symbol"],                                   # keep full symbol
  moomoo_df["symbol"].astype(str).str.extract(r"^([A-Za-z]+)").iloc[:, 0]  # extract letters
)

# extract the option expiration date from Symbol
moomoo_df["expiration_date"] = moomoo_df["symbol"].str.extract(r"(\d{6})")
moomoo_df["expiration_date"] = pd.to_datetime(moomoo_df["expiration_date"], format="%y%m%d")
moomoo_df["expiration_date"] = moomoo_df["expiration_date"].dt.strftime("%d %b %y")

# identify if trade is OPT or STK and if is OPT then is it a call or put
moomoo_df["security_type"] = moomoo_df["name"].astype(str).str.contains(r"\d").map(
    {True: "OPT", False: "STK"}
)
moomoo_df["option type"] = moomoo_df["symbol"].str.extract(r"\d{6}([CP])")

moomoo_df["option type"] = moomoo_df.apply(
    lambda row: "CALL" if row["option type"] == "C" and row["security_type"] == "OPT"
    else "PUT" if row["option type"] == "P" and row["security_type"] == "OPT"
    else None,
    axis=1
)

# extract the strike price from optuons
moomoo_df["strike_raw"] = moomoo_df["symbol"].str.extract(r"[A-Za-z](\d+)$")
moomoo_df["strike_raw"] = pd.to_numeric(moomoo_df["strike_raw"], errors="coerce")
moomoo_df["strike price"] = moomoo_df["strike_raw"] / 1000

# extract and convert the order time to proper date
moomoo_df["fill time"] = moomoo_df["fill time"].str.replace(r"\s[A-Z]{2,4}$", "", regex=True)
moomoo_df["fill time"] = pd.to_datetime(
    moomoo_df["fill time"],
    format="%b %d, %Y %H:%M:%S",
    errors="coerce"
)

moomoo_df["fill time"] = moomoo_df["fill time"].dt.strftime("%d %b %y")
# 1. Filter and make an explicit copy to avoid SettingWithCopyWarning
moomoo_stock_df = moomoo_df[moomoo_df["security_type"] == "STK"].copy()

# Clean 'order amount' string to numeric
moomoo_stock_df["order amount"] = (
    moomoo_stock_df["order amount"]
    .astype(str)
    .str.replace(r"[$,]", "", regex=True)
    .str.strip()
)
moomoo_stock_df["order amount"] = pd.to_numeric(moomoo_stock_df["order amount"], errors="coerce")

# Map transaction side to signed values
sign = moomoo_stock_df["side"].map({"Buy": 1, "Sell": -1}).fillna(0)

moomoo_stock_df["order qty"] = moomoo_stock_df["order qty"] * sign
moomoo_stock_df["order amount"] = moomoo_stock_df["order amount"] * sign

# 2. Group by stock
moomoo_stock_df = moomoo_stock_df.groupby("stock", as_index=False).agg({
    "order qty": "sum",
    "order amount": "sum",
    "total": "sum",
    "security_type": "first",
    "markets": "first"
})

# 3. Filter out zero/negative quantity FIRST to prevent division by zero
moomoo_stock_df = moomoo_stock_df[moomoo_stock_df["order qty"] >= 0].copy()

# 4. Compute average price safely
moomoo_stock_df["average_price"] = (
    moomoo_stock_df["order amount"] / moomoo_stock_df["order qty"]
)

# 1. Get unique tickers only where order qty is not 0
active_tickers = (
    moomoo_stock_df[moomoo_stock_df["order qty"] != 0]["stock"]
    .unique()
    .tolist()
)

# 2. Fetch the latest live price from Yahoo Finance
price_data = yf.download(active_tickers, period="1d", interval="1m")["Close"]
live_prices = price_data.iloc[-1] if not price_data.empty else {}

# 3. Create the new column using np.where to check the condition
# If order qty != 0, map the ticker to its live price; otherwise, leave it as NaN (or 0)
moomoo_stock_df["live_price"] = np.where(
    moomoo_stock_df["order qty"] != 0,
    moomoo_stock_df["stock"].map(live_prices),
    np.nan,  # You can replace np.nan with 0 if preferred
)

moomoo_stock_df["realized p&l"] = np.where(
    moomoo_stock_df["order qty"] == 0,
    (moomoo_stock_df["order amount"] * -1) - moomoo_stock_df["total"],  # <-- Added comma here
    np.nan,
)

# Calculate Unrealised P&L where order qty > 0
moomoo_stock_df["unrealized p&l"] = np.where(
    moomoo_stock_df["order qty"] > 0,
    (moomoo_stock_df["live_price"] - moomoo_stock_df["average_price"])
    * moomoo_stock_df["order qty"],
    np.nan,  # Fills closed positions (qty <= 0) with NaN
)
moomoo_option_df = moomoo_df[moomoo_df["security_type"] == "OPT"].copy()

# Remove commas and convert 'order amount' to numeric
moomoo_option_df['order amount'] = moomoo_option_df['order amount'].astype(str).str.replace(',', '', regex=False)
moomoo_option_df['order amount'] = pd.to_numeric(moomoo_option_df['order amount'], errors='coerce')

# Remove commas and convert 'total' to numeric
moomoo_option_df['total'] = moomoo_option_df['total'].astype(str).str.replace(',', '', regex=False)
moomoo_option_df['total'] = pd.to_numeric(moomoo_option_df['total'], errors='coerce')

moomoo_option_df["order amount"] = pd.to_numeric(moomoo_option_df["order amount"], errors="coerce")

is_opt = moomoo_option_df["security_type"].astype(str).str.strip() == "OPT"
is_zero = moomoo_option_df["order amount"].fillna(0) == 0

# Drop only rows where order amount is 0 AND security_type is OPT
moomoo_option_df = moomoo_option_df[~(is_zero & is_opt)].reset_index(drop=True)

# Multiply order amount by -1 if side is Buy and security_type is OPT
mask = (
    (moomoo_option_df["side"].astype(str).str.strip() == "Buy")
    & (moomoo_option_df["security_type"].astype(str).str.strip() == "OPT")
)
moomoo_option_df.loc[mask, "order amount"] = moomoo_option_df.loc[mask, "order amount"] * -1

moomoo_option_df['pl'] = moomoo_option_df['order amount'] - moomoo_option_df['total']
# Rename 'markets' to 'market' for consistency with tiger_option_df
moomoo_option_df = moomoo_option_df.drop(columns=[
    'side', 'symbol', 'name', 'order price', 'strike_raw', 'order amount', 'total'])

tiger_df.columns = tiger_df.columns.str.lower()
# extract stock
tiger_df["stock"] = tiger_df["symbol"].str.extract(r"^([^\d]*)")

# extract expiration date
tiger_df["expiration_date"] = tiger_df["symbol"].str.extract(r"(\d{8})")
tiger_df["expiration_date"] = pd.to_datetime(tiger_df["expiration_date"], format="%Y%m%d")
tiger_df["expiration_date"] = tiger_df["expiration_date"].dt.strftime("%d %b %y")

today = pd.Timestamp.today()

tiger_df["fill time"] = today - pd.to_timedelta(tiger_df["position days"], unit="D")
tiger_df["fill time"] = tiger_df["fill time"].dt.strftime("%d %b %y")
tiger_df["option type"] = tiger_df["symbol"].str.extract(r"\b(PUT|CALL)\b")

tiger_df["option type"] = tiger_df.apply(
    lambda row: "CALL" if row["option type"] == "CALL" and row["security type"] == "OPT"
    else "PUT" if row["option type"] == "PUT" and row["security type"] == "OPT"
    else None,
    axis=1
)

tiger_df["strike price"] = tiger_df["symbol"].str.split().str[-1]
tiger_df["strike price"] = pd.to_numeric(tiger_df["strike price"], errors="coerce")

tiger_df.rename(columns={'market': 'markets'}, inplace=True)
tiger_option_df = tiger_df[tiger_df["security type"] == "OPT"]

tiger_option_df['pl'] = np.where(tiger_option_df['unrealized p&l'] == 0, tiger_option_df['realized p&l'], tiger_option_df['unrealized p&l'])
# Rename 'security type' to 'security_type' for consistency with moomoo_option_df
tiger_option_df.rename(columns={'security type': 'security_type'}, inplace=True)
tiger_option_df = tiger_option_df.drop(columns=[
    'symbol', 'name', 'currency', 'total p&l', 'dividends',
    'position days','unrealized p&l', 'realized p&l'])
tiger_option_df.rename(columns={'transactions': 'order qty'}, inplace=True)
tiger_stock_df = tiger_df[tiger_df["security type"] == "STK"]

# 1. Filter for rows where dividends are greater than 0 to create the duplicates
div_rows = tiger_stock_df[tiger_stock_df["dividends"] > 0].copy()

# 2. Modify the values on the duplicated rows
div_rows["realized p&l"] = div_rows["dividends"]
div_rows["unrealized p&l"] = 0
div_rows["security type"] = "DIV"

# 3. Append the duplicated rows back to the original DataFrame
tiger_stock_df = pd.concat([tiger_stock_df, div_rows], ignore_index=True)
tiger_stock_df = tiger_stock_df.drop(columns=[
    'symbol', 'name', 'currency', 'total p&l',
    'position days', 'transactions', 'expiration_date',
    'fill time', 'option type', 'strike price', 'dividends'])

# Rename 'security type' to 'security_type' for consistency
tiger_stock_df.rename(columns={'security type': 'security_type'}, inplace=True)
# Rename P&L columns to be consistent
tiger_stock_df.rename(columns={'unrealized p&l': 'unrealized p&l', 'realized p&l': 'realized p&l'}, inplace=True)

ib_stock_df = trading_df[trading_df['AssetClass'] == 'STK']

# --- Placeholder function to fetch live prices ---
# Replace this function or logic with your actual API / data source (e.g., yfinance)
def get_live_price(symbol):
    # Simulated current prices for demonstration purposes
    live_prices = {'KO': 65.50, 'LULU': 225.00, 'MSFT': 420.00, 'NVDA': 145.00}
    return live_prices.get(symbol, 0.0)

# --- Clean hidden formatting variables ---
ib_stock_df.columns = ib_stock_df.columns.str.strip().str.replace(r'[^\w]', '', regex=True)
ib_stock_df['DateTime'] = pd.to_datetime(ib_stock_df['DateTime'], format='%Y%m%d;%H%M%S')
ib_stock_df = ib_stock_df.sort_values(by='DateTime').reset_index(drop=True)

# 2. Process transactions row-by-row
portfolio = {}

for index, row in ib_stock_df.iterrows():
    symbol = row['Symbol']
    qty = row['Quantity']
    price = row['ClosePrice']

    # Track the extra metadata columns here
    currency = row['CurrencyPrimary']
    asset_class = row['AssetClass']

    if symbol not in portfolio:
        portfolio[symbol] = {
            'shares': 0.0,
            'avg_price': 0.0,
            'realized_pnl': 0.0,         # Renamed to strictly track closed-out trade profits
            'markets': currency,
            'security_type': asset_class
        }

    state = portfolio[symbol]

    if qty > 0:  # BUY
        total_cost = (state['shares'] * state['avg_price']) + (qty * price)
        state['shares'] += qty
        state['avg_price'] = total_cost / state['shares']

    elif qty < 0:  # SELL
        sell_qty = abs(qty)
        # Realized P/L only builds up when selling shares
        profit = (price - state['avg_price']) * sell_qty
        state['realized_pnl'] += profit
        state['shares'] -= sell_qty

        # Reset cost basis if position hits zero
        if state['shares'] <= 0:
            state['shares'] = 0.0
            state['avg_price'] = 0.0

# 3. GENERATE COLUMNS DYNAMICALLY WITH LIVE PRICE AND TRUE UNREALIZED P/L
summary_rows = []
for symbol, metrics in portfolio.items():
    qty = metrics['shares']
    avg_price = metrics['avg_price']
    realized_amt = metrics['realized_pnl']

    # Initialize variables for live calculations
    live_price = 0.0
    unrealized_pnl = 0.0

    # If we still hold shares, calculate true live unrealized P/L
    if qty > 0:
        live_price = get_live_price(symbol)
        unrealized_pnl = (live_price - avg_price) * qty

    summary_rows.append({
        'stock': symbol,
        'order qty': qty,
        'average_price': round(avg_price, 2),
        # UPDATED: All currency values below are now pure floats, no dollar signs
        'live_price': round(live_price, 2) if qty > 0 else 0.0,
        'realized p&l': round(realized_amt, 2),
        'unrealized p&l': round(unrealized_pnl, 2),
        'markets': metrics['markets'],
        'security_type': metrics['security_type']
    })

ib_stock_summary_df = pd.DataFrame(summary_rows)
ib_option_df = trading_df[trading_df['AssetClass'] == 'OPT']
# extract the stock ticker from symbol
ib_option_df["stock"] = np.where(
  ib_option_df["Symbol"].astype(str).str.match(r"^\d+$"),   # pure digits (HK stocks)
  ib_option_df["Symbol"],                                   # keep full symbol
  ib_option_df["Symbol"].astype(str).str.extract(r"^([A-Za-z]+)").iloc[:, 0]  # extract letters
)
# extract the option expiration date from Symbol
ib_option_df["expiration_date"] = ib_option_df["Symbol"].str.extract(r"(\d{6})")
ib_option_df["expiration_date"] = pd.to_datetime(ib_option_df["expiration_date"], format="%y%m%d", errors='coerce')
ib_option_df["expiration_date"] = ib_option_df["expiration_date"].dt.strftime("%d %b %y")

# extract the strike price from optuons
ib_option_df["strike_raw"] = ib_option_df["Symbol"].str.extract(r"[A-Za-z](\d+)$")
ib_option_df["strike_raw"] = pd.to_numeric(ib_option_df["strike_raw"], errors="coerce")
ib_option_df["strike price"] = ib_option_df["strike_raw"] / 1000

ib_option_df['order qty'] = ib_option_df['Quantity'].abs()

# 1. Extract the 8 consecutive digits (YYYYMMDD)
ib_option_df["fill time"] = ib_option_df["DateTime"].str.extract(r"(\d{8})")

# 2. Convert to datetime using uppercase %Y for 4-digit years
ib_option_df["fill time"] = pd.to_datetime(ib_option_df["fill time"], format="%Y%m%d", errors='coerce')

# 3. Format to "DD Mmm YY" (e.g., 31 Oct 25)
ib_option_df["fill time"] = ib_option_df["fill time"].dt.strftime("%d %b %y")

# Rename specific columns in-place or assign to DataFrame
ib_option_df = ib_option_df.rename(columns={
    'CurrencyPrimary': 'markets',
    'AssetClass': 'security_type',
    'Put/Call' : 'option type',
    'FifoPnlRealized': 'pl'
})

ib_option_df = ib_option_df.drop(columns=['Symbol', 'Description', 'Expiry', 'DateTime', 'strike_raw', 'Quantity', 'ClosePrice'])
# 1. Extract rows where Description contains 'DIVIDEND'
ib_div_df = div_df[
    div_df['Description'].str.contains('DIVIDEND', case=False, na=False)
].copy() # Using .copy() avoids a hidden SettingWithCopyWarning

# 2. Drop columns you don't need
# Note: Removed 'Put/Call' from the drop list since you are renaming it right after!
ib_div_df = ib_div_df.drop(columns=['Description', 'Expiry', 'Date/Time', 'DividendType', 'Type'])

# 3. Rename columns to your standardized format
ib_div_df = ib_div_df.rename(columns={
    'CurrencyPrimary': 'markets',
    'AssetClass': 'security_type',
    'Put/Call' : 'option_type',
    'Amount': 'realized p&l',
    'Symbol': 'stock'
})

# 4. Set security type explicitly to 'DIV'
ib_div_df['security_type'] = 'DIV'

# 5. Group by stock, SUM the math column, and KEEP the first text string for others
agg_rules = {
    'realized p&l': 'sum',
    'markets': 'first',
    'security_type': 'first'
}

ib_div_df = ib_div_df.groupby('stock').agg(agg_rules).reset_index()

# 6. Sort by the highest profit
ib_div_df = ib_div_df.sort_values(by='realized p&l', ascending=False)
# 1. Add the "Brokers" column to each DataFrame
moomoo_stock_df['Brokers'] = 'Moomoo'
tiger_stock_df['Brokers'] = 'Tiger'
ib_stock_summary_df['Brokers'] = 'IB'
ib_div_df['Brokers'] = 'IB'

# 1.5 Cleanly reset the row indices to prevent internal alignment errors
moomoo_stock_df = moomoo_stock_df.reset_index(drop=True)
tiger_stock_df = tiger_stock_df.reset_index(drop=True)
ib_stock_summary_df = ib_stock_summary_df.reset_index(drop=True)

# 2. Stack the DataFrames vertically (This will now run smoothly!)
combined_stock_df = pd.concat([moomoo_stock_df, tiger_stock_df, ib_stock_summary_df, ib_div_df], ignore_index=True)

# 3. Clean column names
combined_stock_df.columns = (
    combined_stock_df.columns
    .str.replace(r'[&%()\- ]', '_', regex=True)
    .str.replace(r'_{2,}', '_', regex=True)
    .str.strip('_')
)

# 4. Fill NaNs and calculate P&L
cols_to_fill = ['realized_p_l', 'unrealized_p_l']
combined_stock_df[cols_to_fill] = combined_stock_df[cols_to_fill].fillna(0)
combined_stock_df['pl'] = combined_stock_df['unrealized_p_l'] + combined_stock_df['realized_p_l']

# 1. Add the "Brokers" column to each DataFrame
moomoo_option_df['Brokers'] = 'Moomoo'
tiger_option_df['Brokers'] = 'Tiger'
ib_option_df['Brokers'] = 'IB'

# 2. Stack the DataFrames vertically, matching column names
combined_option_df = pd.concat([moomoo_option_df, tiger_option_df, ib_option_df], ignore_index=True)
combined_option_df.columns = (
    combined_option_df.columns
    .str.replace(r'[&%()\- ]', '_', regex=True) # Replace special characters with _
    .str.replace(r'_{2,}', '_', regex=True)     # Clean up any double underscores __
    .str.strip('_')                            # Strip leading/trailing underscores
)
combined_option_df

# 1. Convert month_year to datetime to allow relative date comparison
# (Format argument is auto-inferred; adjust if yours is custom, e.g., format='%b %Y')
investment_summary['month_year_dt'] = pd.to_datetime(investment_summary['month_year'])

# 2. Get the first day of the current month
first_of_this_month = pd.Timestamp.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)

# 3. Filter for Crypto, non-zero P&L, and month_year strictly before current month (< first_of_this_month)
crypto_pl_df = investment_summary[
    (investment_summary['Brokers'].str.contains('Crypto', case=False, na=False)) &
    (investment_summary['P_L'] != 0) &
    (investment_summary['month_year_dt'] < first_of_this_month)
][['month_year', 'Brokers', 'P_L']]

combined_df = pd.concat([combined_option_df, combined_stock_df], ignore_index=True)

# Ensure 'realized_p_l', 'unrealized_p_l', and 'pl' are numeric
# These columns might contain string values (e.g., from ib_stock_summary_df) which prevents multiplication.
numeric_cols_to_clean = ['realized_p_l', 'unrealized_p_l', 'pl']
for col in numeric_cols_to_clean:
    if col in combined_df.columns:
        combined_df[col] = combined_df[col].astype(str).str.replace(r'[$,]', '', regex=True)
        combined_df[col] = pd.to_numeric(combined_df[col], errors='coerce').fillna(0)

# Fetch live currency rates against SGD
usd_sgd = yf.Ticker("USDSGD=X").history(period="1d")['Close'].iloc[-1]
hkd_sgd = yf.Ticker("HKDSGD=X").history(period="1d")['Close'].iloc[-1]

# 2. Define conditions based on the market column
conditions = [
    combined_df['markets'].str.upper().str.contains('US|USD', na=False),
    combined_df['markets'].str.upper().str.contains('HK|HKD', na=False),
    combined_df['markets'].str.upper().str.contains('SG|SGD', na=False)
]

choices = [
    usd_sgd,
    hkd_sgd,
    1.0
]

# 3. Create the FX rate column and calculate SGD value
combined_df['fx_rate'] = np.select(conditions, choices, default=1.0)
combined_df['realized_p_l'] = combined_df['realized_p_l'] * combined_df['fx_rate']
combined_df['unrealized_p_l'] = combined_df['unrealized_p_l'] * combined_df['fx_rate']
combined_df['pl'] = combined_df['pl'] * combined_df['fx_rate']
combined_df['stock'] = combined_df['stock'].str.strip().str.upper()

# Sector mapping lookup
SECTOR_LOOKUP = {
    # Main Tech Sector Names
    'Information Technology': 'Tech',
    'Technology': 'Tech',                           # Common alternative API naming
    'Semiconductors': 'Tech',                        # Sometimes returned as sector/industry
    'Software': 'Tech',

    # Communication
    'Communication Services': 'Communication',
    'Telecommunications': 'Communication',           # Older/alternative provider label
    'Media & Entertainment': 'Communication',

    # Consumer
    'Consumer Cyclical': 'Consumer',
    'Consumer Defensive': 'Consumer',
    'Consumer Discretionary': 'Consumer',           # Official GICS name for Cyclical
    'Consumer Staples': 'Consumer',                 # Official GICS name for Defensive

    # Financials
    'Financial Services': 'Financial',
    'Financials': 'Financial',
    'Banking': 'Financial',

    # Commodities & Energy
    'Basic Materials': 'Commodity',
    'Materials': 'Commodity',                        # Shortened GICS name
    'Energy': 'Commodity',
    'Utilities': 'Commodity'                        # Often grouped with hard assets/commodities
}

def get_stock_category(ticker):
    try:
        # Handle Gold/Commodity ETFs directly by symbol pattern
        if ticker in ['IAU', 'GLD', 'SLV', 'USO']:
            return 'Commodity'

        info = yf.Ticker(ticker).info
        sector = info.get('sector', '')
        quote_type = info.get('quoteType', '')

        # Crypto check
        if quote_type == 'CRYPTOCURRENCY' or 'Crypto' in sector or str(ticker).endswith('-USD'):
            return 'Crypto'

        # Return mapped sector or default to 'Other'
        return SECTOR_LOOKUP.get(sector, 'Other')

    except Exception:
        return 'Other'

# 1. Extract only unique tickers (dropna removes null values if any exist)
unique_stocks = combined_df['stock'].dropna().drop_duplicates().tolist()

# 2. Fetch categories ONLY for unique tickers (Fast: runs yfinance once per unique ticker)
stock_type_mapping = {ticker: get_stock_category(ticker) for ticker in unique_stocks}

# 3. Map back to the full DataFrame instantly
combined_df['stock_type'] = combined_df['stock'].map(stock_type_mapping).fillna('Other')
# 1. Create a formatted DataFrame aligned with combined_df structure
crypto_formatted = pd.DataFrame(index=crypto_pl_df.index)

# 2. Map existing crypto columns to combined_df schema
# 'Brokers' maps to 'Brokers', 'security_type', and 'stock_type'
crypto_formatted['Brokers'] = crypto_pl_df['Brokers']
crypto_formatted['security_type'] = crypto_pl_df['Brokers']
crypto_formatted['stock_type'] = crypto_pl_df['Brokers']
crypto_formatted['stock'] = crypto_pl_df['Brokers']

# 'P_L' maps to 'pl'
crypto_formatted['pl'] = crypto_pl_df['P_L']

# 3. Fill remaining combined_df columns with NaN
for col in combined_df.columns:
    if col not in crypto_formatted.columns:
        crypto_formatted[col] = np.nan

# Reorder columns to match combined_df exactly
crypto_formatted = crypto_formatted[combined_df.columns]

# 4. Concatenate into combined_df
combined_df = pd.concat([combined_df, crypto_formatted], ignore_index=True)

combined_df['option_type'] = combined_df['option_type'].map({'PUT': 'P', 'CALL': 'C'})
combined_df = combined_df.drop(columns=['fx_rate', 'total', 'order_amount'])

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

# 1. CPF: Sum Cumulative_Amount across OA, SA, MA by month_year -> column 'CPF'
cpf_monthly_total = grouped_monthly.copy()
cpf_monthly_total["month_year"] = (
    pd.to_datetime(cpf_monthly_total["Month_Year"])
    .dt.to_period("M")
    .dt.to_timestamp()
    .astype("datetime64[ns]")
)
cpf_monthly_total = (
    cpf_monthly_total.groupby("month_year", as_index=False)["Cumulative_Amount"]
    .sum()
    .rename(columns={"Cumulative_Amount": "CPF"})
)

# 2. Salary: Clean Amount, parse MM-DD-YYYY dates, sum by month_year -> column 'salary'
salary_df = salary.copy()
salary_df["Amount"] = (
    pd.to_numeric(
        salary_df["Amount"].astype(str).str.replace(r"[^\d\.-]", "", regex=True),
        errors="coerce",
    )
    .fillna(0.0)
)
salary_df["month_year"] = (
    pd.to_datetime(salary_df["Date"], format="%m-%d-%Y", errors="coerce")
    .dt.to_period("M")
    .dt.to_timestamp()
    .astype("datetime64[ns]")
)
salary_monthly = (
    salary_df.groupby("month_year", as_index=False)["Amount"]
    .sum()
    .rename(columns={"Amount": "salary"})
)

# 3. Savings: Clean Savings column, parse MM-DD-YYYY dates, sum by month_year -> column 'saving'
saving_df = savings.copy()
saving_df["Savings"] = (
    pd.to_numeric(
        saving_df["Savings"].astype(str).str.replace(r"[^\d\.-]", "", regex=True),
        errors="coerce",
    )
    .fillna(0.0)
)
saving_df["month_year"] = (
    pd.to_datetime(saving_df["Date"], format="%m-%d-%Y", errors="coerce")
    .dt.to_period("M")
    .dt.to_timestamp()
    .astype("datetime64[ns]")
)
saving_monthly = (
    saving_df.groupby("month_year", as_index=False)["Savings"]
    .sum()
    .rename(columns={"Savings": "saving"})
)

# 4. Ensure merge keys match datetime64[ns] across all monthly tables
monthly_investment_summary["month_year"] = pd.to_datetime(monthly_investment_summary["month_year"]).astype("datetime64[ns]")
monthly_expense["month_year"] = pd.to_datetime(monthly_expense["month_year"]).astype("datetime64[ns]")

# 5. Merge CPF, salary, saving, and monthly_expense into monthly_investment_summary
for df_to_merge in [cpf_monthly_total, salary_monthly, saving_monthly, monthly_expense]:
    monthly_investment_summary = pd.merge(
        monthly_investment_summary,
        df_to_merge,
        on="month_year",
        how="left",
    )

# 6. Merge Expense Ratio based on Year
er_df = expenseratio.copy()
er_df["Year"] = pd.to_numeric(er_df["Year"], errors="coerce").astype("Int64")
er_df["Expense_Ratio"] = pd.to_numeric(
    er_df["Expense Ratio"].astype(str).str.replace(r"[^\d\.-]", "", regex=True),
    errors="coerce",
)

monthly_investment_summary["Year"] = (
    pd.to_datetime(monthly_investment_summary["month_year"]).dt.year.astype("Int64")
)
monthly_investment_summary = pd.merge(
    monthly_investment_summary,
    er_df[["Year", "Expense_Ratio"]],
    on="Year",
    how="left",
).drop(columns=["Year"])

# 7. Fill missing values with 0 and sort from latest date first
for col in ["CPF", "salary", "saving", "Total_Expense", "Expense_Ratio"]:
    if col in monthly_investment_summary.columns:
        monthly_investment_summary[col] = monthly_investment_summary[col].fillna(0.0)

monthly_summary = monthly_investment_summary.sort_values("month_year", ascending=False).reset_index(drop=True)

print(monthly_summary[["month_year", "ending_total_assets", "CPF", "salary", "saving", "Total_Expense", "Expense_Ratio"]].head())

os.makedirs("data/processed", exist_ok=True)
investment_summary.to_csv("data/processed/brokers_monthly_summary.csv", index=False)
combined_df.to_csv("data/processed/brokers.csv", index=False)
summary_df.to_csv("data/processed/summary.csv", index=False)
monthly_summary.to_csv("data/processed/monthly_summary.csv", index=False)

print("Saved summary.csv and monthly_summary.csv to data/processed/")

