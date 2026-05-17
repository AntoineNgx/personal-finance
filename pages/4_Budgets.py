import streamlit as st
import pandas as pd
from datetime import date
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.sheets import fetch_budgets, fetch_transactions, upsert_budget, CATEGORIES
from utils.helpers import (
    fmt_eur_abs, current_month_str, month_label,
    get_available_months, filter_by_month,
)

st.set_page_config(page_title="Budgets · Finance Tracker", page_icon="🎯", layout="wide")
st.title("🎯 Budgets")

df_all = fetch_transactions()
df_budgets = fetch_budgets()
months = get_available_months(df_all)

selected_month = st.selectbox(
    "Month to manage",
    months,
    format_func=month_label,
    key="budget_month",
)

st.markdown(f"### Budgets for {month_label(selected_month)}")

month_budgets = (
    df_budgets[df_budgets["month"] == selected_month]
    if not df_budgets.empty else pd.DataFrame()
)

# ── Copy last month's budgets ─────────────────────────────────────────────────
idx = months.index(selected_month) if selected_month in months else 0
if idx + 1 < len(months):
    prev_month = months[idx + 1]
    if st.button(f"📋 Copy budgets from {month_label(prev_month)}"):
        prev_budgets = (
            df_budgets[df_budgets["month"] == prev_month]
            if not df_budgets.empty else pd.DataFrame()
        )
        if prev_budgets.empty:
            st.warning("No budgets found for the previous month.")
        else:
            for _, row in prev_budgets.iterrows():
                upsert_budget(selected_month, row["category"], float(row["budget"]))
            st.success(f"Copied {len(prev_budgets)} budgets from {month_label(prev_month)}!")
            st.rerun()

st.markdown("---")

# ── Budget form ───────────────────────────────────────────────────────────────
expense_categories = [c for c in CATEGORIES if c != "Income"]

with st.form("budget_form"):
    st.markdown("**Set budgets per category (€)**")
    budget_inputs = {}
    cols = st.columns(2)
    for i, cat in enumerate(expense_categories):
        existing = 0.0
        if not month_budgets.empty:
            row = month_budgets[month_budgets["category"] == cat]
            if not row.empty:
                existing = float(row["budget"].iloc[0])
        budget_inputs[cat] = cols[i % 2].number_input(
            cat,
            min_value=0.0,
            value=existing,
            step=10.0,
            format="%.2f",
            key=f"budget_{cat}",
        )

    save_btn = st.form_submit_button("💾 Save all budgets", type="primary", use_container_width=True)

if save_btn:
    for cat, amt in budget_inputs.items():
        if amt > 0:
            upsert_budget(selected_month, cat, amt)
    st.success(f"Budgets saved for {month_label(selected_month)}!")
    st.rerun()

st.markdown("---")

# ── Budget vs Actual ──────────────────────────────────────────────────────────
st.subheader("Budget vs Actual")
df_month = filter_by_month(df_all, selected_month)
month_budgets_fresh = (
    fetch_budgets()
)
month_budgets_fresh = (
    month_budgets_fresh[month_budgets_fresh["month"] == selected_month]
    if not month_budgets_fresh.empty else pd.DataFrame()
)

if month_budgets_fresh.empty:
    st.info("No budgets set for this month yet.")
else:
    comparison = []
    for cat in expense_categories:
        brow = month_budgets_fresh[month_budgets_fresh["category"] == cat]
        budget_amt = float(brow["budget"].iloc[0]) if not brow.empty else 0.0
        spent_amt = abs(df_month[(df_month["category"] == cat) & (df_month["amount"] < 0)]["amount"].sum()) if not df_month.empty else 0.0
        remaining = budget_amt - spent_amt
        comparison.append({
            "Category": cat,
            "Budget (€)": budget_amt,
            "Spent (€)": spent_amt,
            "Remaining (€)": remaining,
            "% Used": round(spent_amt / budget_amt * 100, 1) if budget_amt > 0 else 0.0,
        })

    comp_df = pd.DataFrame(comparison)
    comp_df = comp_df[comp_df["Budget (€)"] > 0]

    def color_remaining(val):
        color = "red" if val < 0 else "green"
        return f"color: {color}"

    st.dataframe(
        comp_df.style.applymap(color_remaining, subset=["Remaining (€)"]),
        use_container_width=True,
        hide_index=True,
    )
