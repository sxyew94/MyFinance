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
