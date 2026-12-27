import glob
import os
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Stock P&L Viewer", layout="wide")


@st.cache_data
def load_all_sheets() -> tuple[str, dict[str, pd.DataFrame]]:
    files = [
        f for f in glob.glob("STOCK_P&L_*")
        if os.path.isfile(f) and not os.path.basename(f).startswith("~$")
    ]
    if not files:
        raise FileNotFoundError("No file starting with 'STOCK_P&L_' found in the main folder.")

    latest_file = sorted(files)[-1]

    if latest_file.lower().endswith(".csv"):
        return latest_file, {"Data": pd.read_csv(latest_file, encoding="utf-8-sig")}

    # sheet_name=None loads all Excel tabs as {sheet_name: DataFrame}
    sheets = pd.read_excel(latest_file, sheet_name=None, engine="openpyxl")
    return latest_file, sheets


st.title("Stock P&L Data Explorer")

try:
    filename, sheets = load_all_sheets()
    st.caption(f"Loaded file: **{filename}** ({len(sheets)} tab{'s' if len(sheets) != 1 else ''})")

    tabs = st.tabs(list(sheets.keys()))

    for tab, (sheet_name, df) in zip(tabs, sheets.items()):
        with tab:
            col1, col2 = st.columns(2)
            col1.metric("Rows", df.shape[0])
            col2.metric("Columns", df.shape[1])

            st.dataframe(df, use_container_width=True, height=500)

            with st.expander("Column Types & Missing Values"):
                summary = pd.DataFrame({
                    "dtype": df.dtypes.astype(str),
                    "non_null": df.notna().sum(),
                    "nulls": df.isna().sum(),
                })
                st.dataframe(summary, use_container_width=True)

except FileNotFoundError as e:
    st.error(str(e))
