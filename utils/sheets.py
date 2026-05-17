import streamlit as st
import gspread
from google.oauth2.service_account import Credentials
import pandas as pd
from datetime import date
import uuid

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

CATEGORIES = [
    "Bill",
    "Weekly expense",
    "Travel",
    "Want",
    "Money Exchange",
    "Saving",
    "Income",
]

SOURCES = ["Revolut", "Card", "Cash"]

TRANSACTIONS_HEADERS = [
    "id", "date", "description", "amount", "currency",
    "category", "source", "entry_method", "is_checked", "notes",
]

BUDGETS_HEADERS = ["month", "category", "budget"]


@st.cache_resource
def get_client():
    creds = Credentials.from_service_account_info(
        st.secrets["gcp_service_account"], scopes=SCOPES
    )
    return gspread.authorize(creds)


def get_spreadsheet():
    client = get_client()
    return client.open_by_key(st.secrets["sheets"]["spreadsheet_id"])


def get_transactions_sheet():
    return get_spreadsheet().worksheet("transactions")


def get_budgets_sheet():
    return get_spreadsheet().worksheet("budgets")


@st.cache_data(ttl=60)
def fetch_transactions() -> pd.DataFrame:
    sheet = get_transactions_sheet()
    records = sheet.get_all_records()
    if not records:
        return pd.DataFrame(columns=TRANSACTIONS_HEADERS)
    df = pd.DataFrame(records)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df["is_checked"] = df["is_checked"].map(
        lambda v: True if str(v).upper() in ("TRUE", "1", "YES") else False
    )
    return df


@st.cache_data(ttl=60)
def fetch_budgets() -> pd.DataFrame:
    sheet = get_budgets_sheet()
    records = sheet.get_all_records()
    if not records:
        return pd.DataFrame(columns=BUDGETS_HEADERS)
    df = pd.DataFrame(records)
    df["budget"] = pd.to_numeric(df["budget"], errors="coerce")
    return df


def invalidate_cache():
    fetch_transactions.clear()
    fetch_budgets.clear()


def append_transaction(
    transaction_date: date,
    description: str,
    amount: float,
    currency: str = "EUR",
    category: str = "Weekly expense",
    source: str = "Card",
    entry_method: str = "manual",
    is_checked: bool = False,
    notes: str = "",
) -> str:
    row_id = str(uuid.uuid4())
    sheet = get_transactions_sheet()
    sheet.append_row([
        row_id,
        str(transaction_date),
        description,
        amount,
        currency,
        category,
        source,
        entry_method,
        is_checked,
        notes,
    ])
    invalidate_cache()
    return row_id


def update_transaction_field(row_index: int, field: str, value):
    """row_index is 1-based (including header row = row 1, data starts at row 2)."""
    sheet = get_transactions_sheet()
    col = TRANSACTIONS_HEADERS.index(field) + 1
    sheet.update_cell(row_index, col, value)
    invalidate_cache()


def delete_transaction(row_index: int):
    sheet = get_transactions_sheet()
    sheet.delete_rows(row_index)
    invalidate_cache()


def upsert_budget(month: str, category: str, budget_amount: float):
    sheet = get_budgets_sheet()
    records = sheet.get_all_records()
    for i, rec in enumerate(records, start=2):
        if rec["month"] == month and rec["category"] == category:
            sheet.update_cell(i, 3, budget_amount)
            invalidate_cache()
            return
    sheet.append_row([month, category, budget_amount])
    invalidate_cache()


def append_transactions_bulk(rows: list[dict]):
    sheet = get_transactions_sheet()
    data = []
    for row in rows:
        data.append([
            str(uuid.uuid4()),
            str(row.get("date", "")),
            row.get("description", ""),
            row.get("amount", 0),
            row.get("currency", "EUR"),
            row.get("category", "Weekly expense"),
            row.get("source", "Card"),
            "manual",
            False,
            row.get("notes", ""),
        ])
    sheet.append_rows(data)
    invalidate_cache()
