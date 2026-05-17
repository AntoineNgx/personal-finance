from datetime import date
import pandas as pd


def fmt_eur(amount: float) -> str:
    sign = "+" if amount > 0 else ""
    return f"{sign}€{amount:,.2f}"


def fmt_eur_abs(amount: float) -> str:
    return f"€{abs(amount):,.2f}"


def current_month_str() -> str:
    return date.today().strftime("%Y-%m")


def month_label(month_str: str) -> str:
    try:
        return pd.to_datetime(month_str + "-01").strftime("%B %Y")
    except Exception:
        return month_str


def amount_color(amount: float) -> str:
    if amount > 0:
        return "green"
    if amount < 0:
        return "red"
    return "gray"


def apply_amount_sign(raw_amount: float, transaction_type: str) -> float:
    """Always store expenses as negative, income as positive."""
    if transaction_type == "Expense":
        return -abs(raw_amount)
    return abs(raw_amount)


def get_available_months(df: pd.DataFrame) -> list[str]:
    if df.empty or "date" not in df.columns:
        return [current_month_str()]
    months = (
        df["date"]
        .dropna()
        .dt.to_period("M")
        .astype(str)
        .unique()
        .tolist()
    )
    months.sort(reverse=True)
    return months or [current_month_str()]


def filter_by_month(df: pd.DataFrame, month_str: str) -> pd.DataFrame:
    if df.empty:
        return df
    return df[df["date"].dt.to_period("M").astype(str) == month_str].copy()
