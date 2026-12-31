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

# Search recursively in the GitHub repo for any CSV starting with "PL"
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

# 3. Sum all numeric columns across all brokers by month_year (sorted oldest -> newest for calculations)
monthly_investment_summary = (
    investment_summary.drop(columns=["Brokers"], errors="ignore")
    .groupby("month_year", as_index=False)
    .sum()
    .sort_values("month_year", ascending=True)
    .reset_index(drop=True)
)

# 4. Calculate total portfolio Previous Month Assets, P&L, P&L %, and Time-Weighted Cumulative Return
monthly_investment_summary["previous_month_assets"] = (
    monthly_investment_summary["ending_total_assets"].shift(1).fillna(0.0)
)
monthly_investment_summary.loc[0, "previous_month_assets"] = monthly_investment_summary.loc[0, "Deposit(SGD)"]

full_pnl = (
    monthly_investment_summary["ending_total_assets"]
    - monthly_investment_summary["previous_month_assets"]
    - monthly_investment_summary["Deposit(SGD)"]
    + monthly_investment_summary["Withdraw(SGD)"]
)
first_row_pnl = (
    monthly_investment_summary["ending_total_assets"]
    - monthly_investment_summary["previous_month_assets"]
)

monthly_investment_summary["P&L"] = np.where(
    monthly_investment_summary.index == 0, first_row_pnl, full_pnl
)
monthly_investment_summary["P&L(percent)"] = np.where(
    monthly_investment_summary["previous_month_assets"] != 0,
    monthly_investment_summary["P&L"] / monthly_investment_summary["previous_month_assets"],
    0.0,
)
monthly_investment_summary["Cumulative_R"] = (1 + monthly_investment_summary["P&L(percent)"]).cumprod() - 1

# 5. Fetch S&P 500 historical data
start_date = monthly_investment_summary["month_year"].min().strftime("%Y-%m-%d")
end_date = (monthly_investment_summary["month_year"].max() + pd.Timedelta(days=1)).strftime("%Y-%m-%d")

sp500_data = yf.download("^GSPC", start=start_date, end=end_date)[["Close"]].reset_index()
if isinstance(sp500_data.columns, pd.MultiIndex):
    sp500_data.columns = sp500_data.columns.get_level_values(0)

sp500_data.rename(columns={"Date": "month_year", "Close": "S&P"}, inplace=True)
sp500_data["month_year"] = pd.to_datetime(sp500_data["month_year"]).astype("datetime64[ns]")
sp500_data = sp500_data.sort_values("month_year").reset_index(drop=True)

sp500_data["previous month s&p"] = sp500_data["S&P"].shift(1)
sp500_data["S&P(percent)"] = (sp500_data["S&P"] - sp500_data["previous month s&p"]) / sp500_data["previous month s&p"]
sp500_data["SP500_Cumulative_R"] = (1 + sp500_data["S&P(percent)"].fillna(0)).cumprod() - 1

# 4. Fetch historical Fear & Greed data from Alternative.me API
url = "https://api.alternative.me/fng/?limit=0"
response = requests.get(url).json()

fg_df = pd.DataFrame(response["data"])
fg_df["month_year"] = pd.to_datetime(fg_df["timestamp"].astype(int), unit="s").astype("datetime64[ns]")
fg_df["Fear_and_Greed_Index"] = fg_df["value"].astype(float)
fg_df = fg_df.sort_values("month_year").reset_index(drop=True)

# 7. Merge S&P 500 and Fear & Greed onto the summed monthly table
monthly_investment_summary = pd.merge_asof(
    monthly_investment_summary,
    sp500_data,
    on="month_year",
    direction="backward",
)
monthly_investment_summary = pd.merge_asof(
    monthly_investment_summary,
    fg_df[["month_year", "Fear_and_Greed_Index"]],
    on="month_year",
    direction="backward",
)

# 8. Clean column names and sort from latest date first for display/export
monthly_investment_summary.columns = (
    monthly_investment_summary.columns
    .str.replace(r"[&%()\- ]", "_", regex=True)
    .str.replace(r"_{2,}", "_", regex=True)
    .str.strip("_")
)

monthly_investment_summary = monthly_investment_summary.sort_values("month_year", ascending=False).reset_index(drop=True)
print(monthly_investment_summary.head())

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

summary_df.to_csv("data/processed/summary.csv", index=False)
monthly_summary.to_csv("data/processed/monthly_summary.csv", index=False)

print("Saved summary.csv and monthly_summary.csv to data/processed/")

