import os
import glob
import numpy as np
import pandas as pd

os.makedirs('data/processed', exist_ok=True)
os.makedirs('figures', exist_ok=True)

# 1. Load latest Excel file
latest_file = sorted(glob.glob('data/raw/STOCK_P&L_*.xlsx'))[-1]
tiger_df = pd.read_excel(latest_file, sheet_name=0)
tiger_df.columns = tiger_df.columns.str.strip().str.lower()

# 2. Extract stock ticker (strip trailing spaces)
tiger_df["stock"] = tiger_df["symbol"].str.extract(r"^([^\d]*)")[0].str.strip()

# 3. Extract expiration date (for options)
tiger_df["expiration_date"] = pd.to_datetime(
    tiger_df["symbol"].str.extract(r"(\d{8})")[0], 
    format="%Y%m%d", 
    errors="coerce"
).dt.strftime("%d %b %y")

# 4. Calculate fill time using Singapore timezone
today = pd.Timestamp.now(tz="Asia/Singapore").tz_localize(None)
tiger_df["fill time"] = (today - pd.to_timedelta(tiger_df["position days"], unit="D")).dt.strftime("%d %b %y")

# 5. Extract option type and strike price (only when security type == 'OPT')
is_opt = tiger_df["security type"] == "OPT"
extracted_type = tiger_df["symbol"].str.extract(r"\b(PUT|CALL)\b")[0]
tiger_df["option type"] = np.where(is_opt, extracted_type, None)

raw_strike = tiger_df["symbol"].str.split().str[-1]
tiger_df["strike price"] = pd.to_numeric(np.where(is_opt, raw_strike, np.nan), errors="coerce")

# 6. Rename columns
tiger_df.rename(columns={'market': 'markets'}, inplace=True)

# ==========================================
# 7. BUILD TIGER OPTIONS DATAFRAME
# ==========================================
tiger_option_df = tiger_df[tiger_df["security type"] == "OPT"].copy()

tiger_option_df['pl'] = np.where(
    tiger_option_df['unrealized p&l'] == 0, 
    tiger_option_df['realized p&l'], 
    tiger_option_df['unrealized p&l']
)

tiger_option_df.rename(columns={
    'security type': 'security_type',
    'transactions': 'order qty'
}, inplace=True)

tiger_option_df = tiger_option_df.drop(columns=[
    'symbol', 'name', 'currency', 'total p&l', 'dividends',
    'position days', 'unrealized p&l', 'realized p&l'
])

# ==========================================
# 8. BUILD TIGER STOCK & DIVIDEND DATAFRAME
# ==========================================
tiger_stock_df = tiger_df[tiger_df["security type"] == "STK"].copy()

# Duplicate rows with dividends > 0 as separate DIV entries
div_rows = tiger_stock_df[tiger_stock_df["dividends"] > 0].copy()
div_rows["realized p&l"] = div_rows["dividends"]
div_rows["unrealized p&l"] = 0
div_rows["security type"] = "DIV"

tiger_stock_df = pd.concat([tiger_stock_df, div_rows], ignore_index=True)

tiger_stock_df = tiger_stock_df.drop(columns=[
    'symbol', 'name', 'currency', 'total p&l',
    'position days', 'transactions', 'expiration_date',
    'fill time', 'option type', 'strike price', 'dividends'
])

tiger_stock_df.rename(columns={'security type': 'security_type'}, inplace=True)

# ==========================================
# 9. SAVE & PRINT FOR VERIFICATION
# ==========================================
print("--- TIGER OPTIONS DF ---")
print(tiger_option_df.head().to_string())

print("\n--- TIGER STOCKS & DIV DF ---")
print(tiger_stock_df.head().to_string())

tiger_option_df.to_csv('data/processed/tiger_options.csv', index=False)
tiger_stock_df.to_csv('data/processed/tiger_stocks.csv', index=False)
