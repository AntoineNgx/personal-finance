# Personal Finance Tracker

Mobile-first Streamlit app connected to Google Sheets. Replaces a manual Google Sheets tracker with a proper UI, automatic Revolut transaction logging via Apple Shortcuts, and budget tracking.

## Stack

- **Frontend/Backend:** Python · Streamlit (deployed on Streamlit Community Cloud)
- **Database:** Google Sheets (via Sheets API + Service Account)
- **Auto-logging:** Apple Shortcut → Google Apps Script webhook
- **Hosting:** Streamlit Community Cloud (free tier)

## Setup

### 1. Google Sheet

Create a sheet named `Personal Finance Tracker` with two tabs:

**`transactions` tab headers (row 1):**
```
id | date | description | amount | currency | category | source | entry_method | is_checked | notes
```

**`budgets` tab headers (row 1):**
```
month | category | budget
```

### 2. Google Service Account

1. Go to [console.cloud.google.com](https://console.cloud.google.com)
2. Create project → enable **Google Sheets API** and **Google Drive API**
3. Create a Service Account → download the JSON key
4. Share your Google Sheet with the service account email (Editor access)

### 3. Local development

```bash
pip install -r requirements.txt

# Copy and fill in your credentials
cp .streamlit/secrets.toml.example .streamlit/secrets.toml

streamlit run app.py
```

### 4. Streamlit Community Cloud

1. Push this repo to GitHub (keep it **private**)
2. Go to [share.streamlit.io](https://share.streamlit.io) → connect your repo
3. Set main file to `app.py`
4. Under **Advanced → Secrets**, paste the contents of your `secrets.toml`

### 5. Google Apps Script (Revolut auto-logging)

1. In your Google Sheet: **Extensions → Apps Script**
2. Paste `google_apps_script/Code.gs`
3. Replace `YOUR_SHEET_ID` with your sheet ID
4. Deploy as Web App (Execute as: Me, Access: Anyone)
5. Copy the deployment URL into your Apple Shortcut

### 6. Apple Shortcut

Automation triggered by Revolut notifications:
1. Parse amount + merchant from notification text using regex
2. POST JSON to your Apps Script URL
3. Show confirmation notification

## Pages

| Page | Description |
|---|---|
| Dashboard | Balance, budget progress bars, recent transactions |
| Transactions | Full list with filters, inline edit, delete |
| Add Transaction | Manual entry form (also reachable via floating ➕ button) |
| Budgets | Set/copy monthly budgets, budget vs actual table |
| Analytics | Trend charts, category breakdown, saving rate |
| Import | One-time migration from old Google Sheet |

## Schema

### transactions

| Column | Type | Description |
|---|---|---|
| id | string | UUID |
| date | YYYY-MM-DD | Transaction date |
| description | string | Merchant or note |
| amount | float | Negative = expense, Positive = income |
| currency | string | EUR default |
| category | string | Bill / Weekly expense / Travel / Want / Money Exchange / Saving / Income |
| source | string | Revolut / Card / Cash |
| entry_method | string | auto / manual |
| is_checked | boolean | Manual verification flag |
| notes | string | Optional |

### budgets

| Column | Type | Description |
|---|---|---|
| month | YYYY-MM | Month |
| category | string | Category name |
| budget | float | Budget in EUR |
