import streamlit as st
import pandas as pd
import uuid
from datetime import date
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.sheets import append_transactions_bulk, CATEGORIES

st.set_page_config(page_title="Import · Finance Tracker", page_icon="📥", layout="wide")
st.title("📥 Import — One-time Migration")
st.markdown(
    "Upload your existing Google Sheet (exported as **.xlsx** or **.csv**) to migrate "
    "historical data into the new `transactions` sheet. All imported rows are tagged "
    "`entry_method = manual`."
)

uploaded = st.file_uploader(
    "Upload your old spreadsheet",
    type=["xlsx", "xls", "csv"],
    help="Export your Google Sheet as Excel or CSV first.",
)

if uploaded is None:
    st.stop()

# ── Load file ─────────────────────────────────────────────────────────────────
try:
    if uploaded.name.endswith(".csv"):
        raw = pd.read_csv(uploaded)
        sheets_available = {"Sheet1": raw}
    else:
        xf = pd.ExcelFile(uploaded)
        sheets_available = {name: xf.parse(name) for name in xf.sheet_names}
except Exception as e:
    st.error(f"Could not read file: {e}")
    st.stop()

st.success(f"Found {len(sheets_available)} sheet(s): {', '.join(sheets_available.keys())}")

# ── Sheet / tab selection ─────────────────────────────────────────────────────
selected_sheets = st.multiselect(
    "Select sheets to import",
    list(sheets_available.keys()),
    default=list(sheets_available.keys()),
)

if not selected_sheets:
    st.warning("Select at least one sheet.")
    st.stop()

# ── Column mapping ────────────────────────────────────────────────────────────
st.markdown("### Column mapping")
st.markdown("Map your old column names to the new schema fields.")

combined = pd.concat([sheets_available[s] for s in selected_sheets], ignore_index=True)
old_cols = ["(none)"] + list(combined.columns)

col1, col2 = st.columns(2)
map_date        = col1.selectbox("Date column",        old_cols, key="map_date")
map_description = col2.selectbox("Description column", old_cols, key="map_desc")
map_amount      = col1.selectbox("Amount column",      old_cols, key="map_amt")
map_category    = col2.selectbox("Category column",    old_cols, key="map_cat")
map_source      = col1.selectbox("Source column",      old_cols, key="map_src")
map_notes       = col2.selectbox("Notes column",       old_cols, key="map_notes")

# ── Preview ───────────────────────────────────────────────────────────────────
if st.button("🔍 Preview mapped data"):
    rows = []
    for _, r in combined.iterrows():
        def get(col):
            return r[col] if col != "(none)" else ""

        raw_amount = get(map_amount)
        try:
            amount = float(str(raw_amount).replace(",", ".").replace("€", "").strip())
        except Exception:
            amount = 0.0

        raw_date = get(map_date)
        try:
            parsed_date = pd.to_datetime(raw_date, dayfirst=True).strftime("%Y-%m-%d")
        except Exception:
            parsed_date = str(date.today())

        raw_cat = str(get(map_category)).strip()
        category = raw_cat if raw_cat in CATEGORIES else "Weekly expense"

        raw_src = str(get(map_source)).strip()
        source = raw_src if raw_src in ["Revolut", "Card", "Cash"] else "Card"

        rows.append({
            "date": parsed_date,
            "description": str(get(map_description)),
            "amount": amount,
            "category": category,
            "source": source,
            "notes": str(get(map_notes)),
        })

    st.session_state["import_preview"] = rows
    preview_df = pd.DataFrame(rows).head(20)
    st.markdown(f"**Preview (first 20 of {len(rows)} rows):**")
    st.dataframe(preview_df, use_container_width=True, hide_index=True)

# ── Confirm import ────────────────────────────────────────────────────────────
if "import_preview" in st.session_state and st.session_state["import_preview"]:
    rows = st.session_state["import_preview"]
    st.markdown(f"---\n**Ready to import {len(rows)} rows.**")
    st.warning(
        "This will append all rows to your Google Sheet. "
        "Duplicates are NOT checked automatically — ensure you only import once."
    )

    if st.button("✅ Confirm import", type="primary"):
        with st.spinner(f"Importing {len(rows)} rows…"):
            # Batch in chunks of 500 to avoid Apps Script / API limits
            chunk_size = 500
            for i in range(0, len(rows), chunk_size):
                append_transactions_bulk(rows[i : i + chunk_size])
        st.success(f"✅ {len(rows)} transactions imported successfully!")
        del st.session_state["import_preview"]
