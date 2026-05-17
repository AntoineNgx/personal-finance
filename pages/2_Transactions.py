import streamlit as st
import pandas as pd
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.sheets import (
    fetch_transactions, update_transaction_field, delete_transaction,
    CATEGORIES, SOURCES, TRANSACTIONS_HEADERS,
)
from utils.helpers import (
    fmt_eur, get_available_months, filter_by_month, month_label,
)

st.set_page_config(page_title="Transactions · Finance Tracker", page_icon="📋", layout="wide")
st.title("📋 Transactions")

df_all = fetch_transactions()

# ── Filters ───────────────────────────────────────────────────────────────────
with st.expander("Filters", expanded=True):
    col1, col2, col3, col4 = st.columns(4)

    months = get_available_months(df_all)
    selected_month = col1.selectbox("Month", ["All"] + months, format_func=lambda m: "All months" if m == "All" else month_label(m))

    all_cats = ["All"] + CATEGORIES
    selected_cat = col2.selectbox("Category", all_cats)

    all_sources = ["All"] + SOURCES
    selected_src = col3.selectbox("Source", all_sources)

    entry_opts = ["All", "auto", "manual"]
    selected_entry = col4.selectbox("Entry method", entry_opts)

df = df_all.copy()
if not df.empty:
    if selected_month != "All":
        df = filter_by_month(df, selected_month)
    if selected_cat != "All":
        df = df[df["category"] == selected_cat]
    if selected_src != "All":
        df = df[df["source"] == selected_src]
    if selected_entry != "All":
        df = df[df["entry_method"] == selected_entry]

st.markdown(f"**{len(df)} transactions**")

# ── Add transaction shortcut ──────────────────────────────────────────────────
if st.button("➕ Add Transaction", type="primary"):
    st.switch_page("pages/3_Add_Transaction.py")

st.markdown("---")

if df.empty:
    st.info("No transactions match the current filters.")
else:
    df_sorted = df.sort_values("date", ascending=False).reset_index(drop=True)

    # We need row indices on the sheet (1-based, header = row 1)
    # Re-fetch to get stable row positions from the full df
    full_sorted = df_all.sort_values("date", ascending=False).reset_index(drop=True)

    for idx, row in df_sorted.iterrows():
        amt = row["amount"]
        color = "#28a745" if amt > 0 else ("#007bff" if row["category"] == "Saving" else "#dc3545")
        badge = "🤖 auto" if row["entry_method"] == "auto" else "✍️ manual"
        checked = "✅" if row["is_checked"] else "⬜"

        with st.expander(
            f"{checked} {str(row['date'])[:10]}  ·  **{row['description']}**  ·  "
            f"{fmt_eur(amt)}  ·  {row['category']}  [{badge}]",
            expanded=False,
        ):
            c1, c2 = st.columns(2)
            new_cat = c1.selectbox(
                "Category", CATEGORIES,
                index=CATEGORIES.index(row["category"]) if row["category"] in CATEGORIES else 0,
                key=f"cat_{row['id']}",
            )
            new_desc = c2.text_input("Description", value=row["description"], key=f"desc_{row['id']}")

            c3, c4 = st.columns(2)
            new_checked = c3.checkbox("Verified ✅", value=bool(row["is_checked"]), key=f"chk_{row['id']}")
            new_notes = c4.text_input("Notes", value=str(row["notes"]) if row["notes"] else "", key=f"notes_{row['id']}")

            col_save, col_del = st.columns([1, 1])

            if col_save.button("💾 Save changes", key=f"save_{row['id']}"):
                # Find 1-based sheet row (header=1, data from row 2)
                # Locate the row in the full unfiltered df by id
                full_df = fetch_transactions()
                full_df_reset = full_df.reset_index(drop=True)
                match = full_df_reset[full_df_reset["id"] == row["id"]]
                if not match.empty:
                    sheet_row = int(match.index[0]) + 2  # +1 for 0-based→1-based, +1 for header
                    if new_cat != row["category"]:
                        update_transaction_field(sheet_row, "category", new_cat)
                    if new_desc != row["description"]:
                        update_transaction_field(sheet_row, "description", new_desc)
                    if new_checked != bool(row["is_checked"]):
                        update_transaction_field(sheet_row, "is_checked", new_checked)
                    if new_notes != (str(row["notes"]) if row["notes"] else ""):
                        update_transaction_field(sheet_row, "notes", new_notes)
                    st.success("Saved!")
                    st.rerun()

            if col_del.button("🗑️ Delete", key=f"del_{row['id']}", type="secondary"):
                st.session_state[f"confirm_del_{row['id']}"] = True

            if st.session_state.get(f"confirm_del_{row['id']}", False):
                st.warning("Are you sure? This cannot be undone.")
                if st.button("Yes, delete", key=f"confirm_yes_{row['id']}"):
                    full_df = fetch_transactions()
                    full_df_reset = full_df.reset_index(drop=True)
                    match = full_df_reset[full_df_reset["id"] == row["id"]]
                    if not match.empty:
                        sheet_row = int(match.index[0]) + 2
                        delete_transaction(sheet_row)
                    st.success("Deleted.")
                    st.rerun()

# ── FAB ───────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div style="position:fixed;bottom:2rem;right:2rem;z-index:9999;">
        <a href="/Add_Transaction" target="_self">
            <button style="width:56px;height:56px;border-radius:50%;background:#1f77b4;
                color:white;font-size:28px;border:none;cursor:pointer;
                box-shadow:0 4px 12px rgba(0,0,0,0.3);">＋</button>
        </a>
    </div>
    """,
    unsafe_allow_html=True,
)
