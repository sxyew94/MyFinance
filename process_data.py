import glob
import io
import os
import re
import numpy as np
import pandas as pd
import yfinance as yf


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
moomoo_df = load_latest_file("History-Margin")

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

print(moomoo_stock_df.head())
print(moomoo_option_df.head())
