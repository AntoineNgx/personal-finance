import streamlit as st
import pandas as pd
from datetime import date
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.sheets import fetch_transactions, fetch_budgets, CATEGORIES
from utils.helpers import (
    fmt_eur, fmt_eur_abs, current_month_str, month_label,
    get_available_months, filter_by_month,
)

st.set_page_config(page_title="Dashboard · Finance Tracker", page_icon="📊", layout="wide")
st.title("📊 Dashboard")

# ── Month selector ────────────────────────────────────────────────────────────
df_all = fetch_transactions()
months = get_available_months(df_all)

selected_month = st.selectbox(
    "Month",
    months,
    format_func=month_label,
    key="dashboard_month",
)

df = filter_by_month(df_all, selected_month)
df_budgets = fetch_budgets()
month_budgets = df_budgets[df_budgets["month"] == selected_month] if not df_budgets.empty else pd.DataFrame()

# ── Summary KPIs ──────────────────────────────────────────────────────────────
income    = df[df["amount"] > 0]["amount"].sum() if not df.empty else 0.0
expenses  = df[df["amount"] < 0]["amount"].sum() if not df.empty else 0.0
balance   = income + expenses

col1, col2, col3 = st.columns(3)
col1.metric("Balance",  fmt_eur(balance),  delta=None)
col2.metric("Money In", fmt_eur_abs(income))
col3.metric("Expenses", fmt_eur_abs(expenses))

st.markdown("---")

# ── Revolut vs Card running totals ────────────────────────────────────────────
st.subheader("Source breakdown")
if not df.empty:
    source_totals = (
        df[df["amount"] < 0]
        .groupby("source")["amount"]
        .sum()
        .abs()
        .reset_index()
        .rename(columns={"amount": "spent"})
    )
    cols = st.columns(len(source_totals) if not source_totals.empty else 1)
    for i, row in source_totals.iterrows():
        cols[i].metric(row["source"], fmt_eur_abs(row["spent"]))
else:
    st.info("No transactions this month.")

st.markdown("---")

# ── Budget progress bars ──────────────────────────────────────────────────────
st.subheader("Budget progress")
if not df.empty and not month_budgets.empty:
    for cat in CATEGORIES:
        if cat == "Income":
            continue
        budget_row = month_budgets[month_budgets["category"] == cat]
        if budget_row.empty:
            continue
        budget_amt = float(budget_row["budget"].iloc[0])
        spent_amt  = abs(df[(df["category"] == cat) & (df["amount"] < 0)]["amount"].sum())
        pct = min(spent_amt / budget_amt, 1.0) if budget_amt > 0 else 0.0
        color = "🔴" if pct >= 1.0 else ("🟡" if pct >= 0.8 else "🟢")
        st.markdown(
            f"**{cat}** — {fmt_eur_abs(spent_amt)} / {fmt_eur_abs(budget_amt)} {color}"
        )
        st.progress(pct)
else:
    st.info("Set budgets in the Budgets page to see progress here.")

st.markdown("---")

# ── Last 5 transactions ───────────────────────────────────────────────────────
st.subheader("Recent transactions")
if not df.empty:
    recent = df.sort_values("date", ascending=False).head(5).copy()
    for _, row in recent.iterrows():
        amt = row["amount"]
        sign_class = "amt-positive" if amt > 0 else ("amt-saving" if row["category"] == "Saving" else "amt-negative")
        checked_icon = "✅" if row["is_checked"] else "⬜"
        badge = f'<span class="badge-auto">auto</span>' if row["entry_method"] == "auto" else f'<span class="badge-manual">manual</span>'
        st.markdown(
            f"{checked_icon} **{row['description']}** — "
            f'<span class="{sign_class}">{fmt_eur(amt)}</span> '
            f"· {row['category']} · {row['source']} {badge}",
            unsafe_allow_html=True,
        )
else:
    st.info("No transactions this month.")

# ── Floating action button ────────────────────────────────────────────────────
st.markdown(
    """
    <div class="fab-container">
        <a href="/Add_Transaction" target="_self">
            <button class="fab-btn" title="Add transaction">＋</button>
        </a>
    </div>
    <style>
    .fab-container { position: fixed; bottom: 2rem; right: 2rem; z-index: 9999; }
    .fab-btn {
        width: 56px; height: 56px; border-radius: 50%;
        background: #1f77b4; color: white; font-size: 28px;
        border: none; cursor: pointer;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
    }
    </style>
    """,
    unsafe_allow_html=True,
)
