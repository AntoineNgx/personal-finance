import streamlit as st
from datetime import date
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.sheets import append_transaction, CATEGORIES, SOURCES
from utils.helpers import apply_amount_sign, fmt_eur_abs

st.set_page_config(page_title="Add Transaction · Finance Tracker", page_icon="➕", layout="centered")
st.title("➕ Add Transaction")
st.markdown("Manually log any expense, income, or transfer.")

# ── Form ──────────────────────────────────────────────────────────────────────
with st.form("add_transaction_form", clear_on_submit=True):
    # Transaction type toggle
    tx_type = st.radio(
        "Transaction type",
        ["Expense", "Money In"],
        horizontal=True,
        help="Expenses are stored as negative amounts; money-in as positive.",
    )

    col1, col2 = st.columns(2)
    tx_date = col1.date_input("Date", value=date.today())
    tx_amount = col2.number_input(
        "Amount (€)",
        min_value=0.01,
        step=0.01,
        format="%.2f",
        help="Enter the absolute value — the sign is applied automatically.",
    )

    tx_description = st.text_input("Description", placeholder="e.g. Lidl, Salary, Rent…")

    col3, col4 = st.columns(2)
    default_cat = CATEGORIES.index("Weekly expense")
    tx_category = col3.selectbox("Category", CATEGORIES, index=default_cat)
    tx_source   = col4.selectbox("Source", SOURCES, index=SOURCES.index("Card"))

    tx_notes = st.text_area("Notes (optional)", height=80)

    submitted = st.form_submit_button("💾 Save transaction", type="primary", use_container_width=True)

if submitted:
    if not tx_description.strip():
        st.error("Please enter a description.")
    elif tx_amount <= 0:
        st.error("Amount must be greater than zero.")
    else:
        signed_amount = apply_amount_sign(tx_amount, tx_type)
        row_id = append_transaction(
            transaction_date=tx_date,
            description=tx_description.strip(),
            amount=signed_amount,
            currency="EUR",
            category=tx_category,
            source=tx_source,
            entry_method="manual",
            is_checked=False,
            notes=tx_notes.strip(),
        )
        st.success(
            f"✅ {fmt_eur_abs(tx_amount)} logged under **{tx_category}** "
            f"({'expense' if tx_type == 'Expense' else 'income'})"
        )
        st.balloons()

st.markdown("---")
st.markdown("**Common entries:**")
examples = [
    ("Rent (Card · Bill)", "Card", "Bill", "697.00"),
    ("Salary (Card · Income)", "Card", "Income", "2,979.00"),
    ("Market (Cash · Weekly expense)", "Cash", "Weekly expense", "15.00"),
    ("Revolut top-up (Money Exchange)", "Card", "Money Exchange", "200.00"),
]
for label, src, cat, amt in examples:
    st.caption(f"• {label} — €{amt}")
