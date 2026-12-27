import glob
import io
import json
import os
import re
import gspread
import numpy as np
import pandas as pd
import yfinance as yf
from google.oauth2.service_account import Credentials

# ==========================================
# 1. Authenticate & Load Google Sheet
# ==========================================
SCOPES = ["https://googleapis.com"]
SHEET_ID = "17B8So56dDcPufRE9P7P5uqAkh13Ts0qsFB2DQJo9qUo"

try:
    from google.colab import auth
    from google.auth import default
    auth.authenticate_user()
    creds, _ = default()
except ImportError:
    gcp_key_path = os.getenv("GCP_KEY_PATH", "gcp_key.json")
    gcp_sa_key_json = os.getenv("GCP_SA_KEY")

    if os.path.exists(gcp_key_path):
        creds = Credentials.from_service_account_file(gcp_key_path, scopes=SCOPES)
    elif gcp_sa_key_json:
        creds = Credentials.from_service_account_info(json.loads(gcp_sa_key_json), scopes=SCOPES)
    else:
        raise FileNotFoundError("Set GCP_SA_KEY in GitHub Secrets or place gcp_key.json locally.")

gc = gspread.authorize(creds)
spreadsheet = gc.open_by_key(SHEET_ID)
worksheet = spreadsheet.worksheet("investment")

raw_rows = worksheet.get_all_values()
investment_summary = pd.DataFrame(raw_rows[1:], columns=raw_rows[0])
print(f"Loaded Google Sheet 'investment' (Shape: {investment_summary.shape})")
print(investment_summary.head())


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
    if latest_file.lower().endswith(".csv"):
        return pd.read_csv(latest_file, encoding="utf-8-sig")
    return pd.read_excel(latest_file, sheet_name=sheet_name, engine="openpyxl")


# 1. Load Tiger & Moomoo files
tiger_df = load_latest_file("STOCK_P&L_")
moomoo_df = load_latest_file("History-Margin"0)

# 2. Load IBKR files (PL*)
ib_files = sorted(
    (
        f for f in glob.glob("PL*")
        if os.path.isfile(f) and not os.path.basename(f).startswith("~$")
    ),
    key=natural_key,
)
if not ib_files:
    raise FileNotFoundError("No files starting with 'PL' found in the main folder.")

tables_by_index = {}

for file_path in ib_files:
    file_name = os.path.basename(file_path)
    print(f"Processing IBKR: {file_name}")

    raw_texts = []
    if file_path.lower().endswith(".csv"):
        with open(file_path, "r", encoding="utf-8-sig", errors="ignore") as f:
            raw_texts.append(f.read())
    elif file_path.lower().endswith((".xlsx", ".xls", ".xlsm")):
        sheets = pd.read_excel(file_path, sheet_name=None, header=None, engine="openpyxl")
        for sheet_df in sheets.values():
            raw_texts.append(sheet_df.to_csv(index=False, header=False))
    else:
        continue

    for text in raw_texts:
        lines = text.splitlines(keepends=True)
        header_indices = [
            idx for idx, line in enumerate(lines)
            if line.split(",")[0].strip().replace('"', "") == "CurrencyPrimary"
        ]

        if not header_indices:
            print(f"  --> No 'CurrencyPrimary' header found in {file_name}. Skipping.")
            continue

        for i, start_idx in enumerate(header_indices):
            end_idx = header_indices[i + 1] if i + 1 < len(header_indices) else len(lines)
            table_chunk = "".join(lines[start_idx:end_idx])

            try:
                df = pd.read_csv(io.StringIO(table_chunk)).dropna(how="all")
                df["SourceFile"] = file_name
                tables_by_index.setdefault(i, []).append(df)
                print(f"  --> Table {i + 1} extracted (Shape: {df.shape})")
            except Exception as e:
                print(f"  --> Error parsing Table {i + 1}: {e}")

combined_tables = {
    f"Table_{idx + 1}": pd.concat(df_list, ignore_index=True)
    for idx, df_list in tables_by_index.items()
}


def basic_clean(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    first_col = df.columns[0]
    df = df[df[first_col].notna()]
    df = df[~df[first_col].astype(str).isin([first_col, "Total"])]
    data_cols = [c for c in df.columns if c != "SourceFile"]
    return df.drop_duplicates(subset=data_cols).reset_index(drop=True)


balance_df = basic_clean(combined_tables.get("Table_1", pd.DataFrame()).copy())
trading_df = basic_clean(combined_tables.get("Table_2", pd.DataFrame()).copy())
div_df = basic_clean(combined_tables.get("Table_3", pd.DataFrame()).copy())

# 3. Export all 5 DataFrames to data/processed/ so you can inspect them on GitHub
os.makedirs("data/processed", exist_ok=True)
outputs = {
    "tiger": tiger_df,
    "moomoo": moomoo_df,
    "ib_balance": balance_df,
    "ib_trading": trading_df,
    "ib_dividends": div_df,
}

for name, df in outputs.items():
    df.to_csv(f"data/processed/{name}.csv", index=False)
    print(f"\n=== {name} ({df.shape}) ===")
    print("Columns:", list(df.columns))
    print(df.head(3))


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

moomoo_option_df['pl'] = moomoo_option_df['order amount'] - moomoo_option_df['total']
# Rename 'markets' to 'market' for consistency with tiger_option_df
moomoo_option_df = moomoo_option_df.drop(columns=[
    'side', 'symbol', 'name', 'order price', 'strike_raw', 'order amount', 'total'])

# IB 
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

print(combined_stock_df.head())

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
print(combined_option_df)
