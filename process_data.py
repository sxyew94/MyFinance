import glob
import os
import pandas as pd
import numpy as np

files = [
    f for f in glob.glob("STOCK_P&L_*")
    if os.path.isfile(f) and not os.path.basename(f).startswith("~$")
]
if not files:
    raise FileNotFoundError("No file starting with 'STOCK_P&L_' found in the main folder.")

latest_file = sorted(files)[-1]
print(f"Loading: {latest_file}")

if latest_file.lower().endswith(".csv"):
    tiger_df = pd.read_csv(latest_file, encoding="utf-8-sig")
else:
    tiger_df = pd.read_excel(latest_file, sheet_name=0, engine="openpyxl")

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

print(tiger_stock_df.head())
print(tiger_option_df.head())
