import streamlit as st

st.set_page_config(
    page_title="Finance Tracker",
    page_icon="💶",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Mobile-friendly global CSS
st.markdown(
    """
    <style>
    /* Floating action button */
    .fab-container {
        position: fixed;
        bottom: 2rem;
        right: 2rem;
        z-index: 9999;
    }
    .fab-btn {
        width: 56px;
        height: 56px;
        border-radius: 50%;
        background: #1f77b4;
        color: white;
        font-size: 28px;
        border: none;
        cursor: pointer;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        display: flex;
        align-items: center;
        justify-content: center;
    }
    /* Wider number inputs on mobile */
    input[type=number] { font-size: 1.1rem !important; }
    /* Category badges */
    .badge-auto {
        background: #d4edda; color: #155724;
        padding: 2px 8px; border-radius: 12px; font-size: 0.75rem;
    }
    .badge-manual {
        background: #cce5ff; color: #004085;
        padding: 2px 8px; border-radius: 12px; font-size: 0.75rem;
    }
    /* Amount colors */
    .amt-positive { color: #28a745; font-weight: 600; }
    .amt-negative { color: #dc3545; font-weight: 600; }
    .amt-saving   { color: #007bff; font-weight: 600; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.sidebar.title("💶 Finance Tracker")
st.sidebar.markdown("---")

st.title("Welcome")
st.markdown(
    "Use the sidebar to navigate. Quick links:"
)
col1, col2, col3 = st.columns(3)
col1.page_link("pages/1_Dashboard.py",    label="📊 Dashboard",        icon="📊")
col2.page_link("pages/2_Transactions.py", label="📋 Transactions",     icon="📋")
col3.page_link("pages/3_Add_Transaction.py", label="➕ Add Transaction", icon="➕")
col4, col5, col6 = st.columns(3)
col4.page_link("pages/4_Budgets.py",   label="🎯 Budgets",   icon="🎯")
col5.page_link("pages/5_Analytics.py", label="📈 Analytics", icon="📈")
col6.page_link("pages/6_Import.py",    label="📥 Import",    icon="📥")
