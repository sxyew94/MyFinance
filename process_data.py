import glob
import os
import pandas as pd

# Find the latest file starting with STOCK_P&L_ in the main folder
files = [
    f for f in glob.glob("STOCK_P&L_*")
    if os.path.isfile(f) and not os.path.basename(f).startswith("~$")
]
if not files:
    raise FileNotFoundError("No file starting with 'STOCK_P&L_' found in the main folder.")

latest_file = sorted(files)[-1]
print(f"Loading: {latest_file}")

if latest_file.lower().endswith(".csv"):
    df = pd.read_csv(latest_file, encoding="utf-8-sig")
else:
    # Loads the first sheet (or pass sheet_name="YourSheetName" / sheet_name=None for all tabs)
    df = pd.read_excel(latest_file, sheet_name=0, engine="openpyxl")

df.head()
