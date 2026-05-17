import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.sheets import fetch_transactions, CATEGORIES
from utils.helpers import fmt_eur, fmt_eur_abs, current_month_str, month_label, filter_by_month, get_available_months

st.set_page_config(page_title="Analytics · Finance Tracker", page_icon="📈", layout="wide")
st.title("📈 Analytics")

df_all = fetch_transactions()

if df_all.empty:
    st.info("No transaction data available yet.")
    st.stop()

df_all["month"] = df_all["date"].dt.to_period("M").astype(str)

# ── Monthly spending trend (last 6 months) ────────────────────────────────────
st.subheader("Monthly spending trend — last 6 months")

monthly = (
    df_all[df_all["amount"] < 0]
    .groupby("month")["amount"]
    .sum()
    .abs()
    .reset_index()
    .sort_values("month")
    .tail(6)
)
monthly["label"] = monthly["month"].apply(month_label)

if not monthly.empty:
    fig_trend = px.line(
        monthly,
        x="label",
        y="amount",
        markers=True,
        labels={"label": "Month", "amount": "Expenses (€)"},
        color_discrete_sequence=["#1f77b4"],
    )
    fig_trend.update_layout(margin=dict(t=20, b=20))
    st.plotly_chart(fig_trend, use_container_width=True)
else:
    st.info("Not enough data for trend chart.")

st.markdown("---")

# ── Category breakdown (current month) ───────────────────────────────────────
months = get_available_months(df_all)
selected_month = st.selectbox("Month for breakdown", months, format_func=month_label)
df_month = filter_by_month(df_all, selected_month)

st.subheader(f"Category breakdown — {month_label(selected_month)}")

if not df_month.empty:
    cat_spend = (
        df_month[df_month["amount"] < 0]
        .groupby("category")["amount"]
        .sum()
        .abs()
        .reset_index()
        .sort_values("amount", ascending=False)
    )
    if not cat_spend.empty:
        fig_bar = px.bar(
            cat_spend,
            x="category",
            y="amount",
            color="category",
            labels={"category": "Category", "amount": "Spent (€)"},
            color_discrete_sequence=px.colors.qualitative.Set2,
        )
        fig_bar.update_layout(showlegend=False, margin=dict(t=20, b=20))
        st.plotly_chart(fig_bar, use_container_width=True)

        # Pie chart
        fig_pie = px.pie(
            cat_spend,
            names="category",
            values="amount",
            color_discrete_sequence=px.colors.qualitative.Set2,
        )
        fig_pie.update_layout(margin=dict(t=20, b=20))
        st.plotly_chart(fig_pie, use_container_width=True)
    else:
        st.info("No expenses this month.")

st.markdown("---")

# ── Biggest expenses ──────────────────────────────────────────────────────────
st.subheader(f"Biggest expenses — {month_label(selected_month)}")
if not df_month.empty:
    biggest = (
        df_month[df_month["amount"] < 0]
        .sort_values("amount")
        .head(10)[["date", "description", "amount", "category", "source"]]
        .copy()
    )
    biggest["date"] = biggest["date"].dt.strftime("%Y-%m-%d")
    biggest["amount"] = biggest["amount"].apply(fmt_eur)
    st.dataframe(biggest, use_container_width=True, hide_index=True)

st.markdown("---")

# ── Saving rate over time ─────────────────────────────────────────────────────
st.subheader("Saving rate over time")
saving_data = []
for m in sorted(df_all["month"].unique()):
    dm = df_all[df_all["month"] == m]
    income   = dm[dm["amount"] > 0]["amount"].sum()
    expenses = dm[dm["amount"] < 0]["amount"].sum().abs()
    if income > 0:
        rate = (income - expenses) / income * 100
        saving_data.append({"month": m, "label": month_label(m), "saving_rate": round(rate, 1)})

if saving_data:
    saving_df = pd.DataFrame(saving_data).tail(12)
    fig_save = px.bar(
        saving_df,
        x="label",
        y="saving_rate",
        labels={"label": "Month", "saving_rate": "Saving rate (%)"},
        color="saving_rate",
        color_continuous_scale=["#dc3545", "#ffc107", "#28a745"],
    )
    fig_save.add_hline(y=0, line_dash="dash", line_color="gray")
    fig_save.update_layout(margin=dict(t=20, b=20), coloraxis_showscale=False)
    st.plotly_chart(fig_save, use_container_width=True)

st.markdown("---")

# ── Auto vs manual entry split ────────────────────────────────────────────────
st.subheader("Entry method split (all time)")
entry_split = (
    df_all.groupby("entry_method")["id"]
    .count()
    .reset_index()
    .rename(columns={"id": "count"})
)
if not entry_split.empty:
    fig_entry = px.pie(
        entry_split,
        names="entry_method",
        values="count",
        color_discrete_map={"auto": "#28a745", "manual": "#1f77b4"},
    )
    st.plotly_chart(fig_entry, use_container_width=True)
