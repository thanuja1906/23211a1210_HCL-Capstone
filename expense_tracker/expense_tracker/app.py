"""Streamlit UI. Run: streamlit run app.py"""
import tempfile
from datetime import date

import streamlit as st

from tracker import (CATEGORIES, TYPES, Database, Transaction, ValidationError, budget_status,
                     category_spending, monthly_summary, monthly_trend)

st.set_page_config(page_title="Smart Expense Tracker", page_icon="💰", layout="wide")
db = Database()  # new connection per rerun (sqlite objects can't cross Streamlit threads)
df = db.dataframe()
page = st.sidebar.radio("Menu", ["Dashboard", "Add", "Manage", "Import / Export"])


def form(old=None, key="f"):
    """Transaction form; returns Transaction on submit, else None."""
    with st.form(key, clear_on_submit=old is None):
        d = st.date_input("Date", date.fromisoformat(old.date) if old else date.today())
        t = st.selectbox("Type", TYPES, index=TYPES.index(old.type) if old else 1)
        c = st.selectbox("Category", CATEGORIES, index=CATEGORIES.index(old.category) if old else 0)
        a = st.number_input("Amount", min_value=0.0, step=10.0, value=old.amount if old else 0.0)
        s = st.text_input("Description", old.description if old else "")
        if st.form_submit_button("Save"):
            try:
                return Transaction(d.isoformat(), t, c, a, s)
            except ValidationError as e:
                st.error(str(e))


if page == "Dashboard":
    st.title("💰 Smart Expense Tracker")
    months = sorted(df["date"].str[:7].unique(), reverse=True) if len(df) else [date.today().strftime("%Y-%m")]
    m = st.selectbox("Month", months)
    s = monthly_summary(df, m)
    c1, c2, c3 = st.columns(3)
    c1.metric("Income", f"{s['income']:,.2f}")
    c2.metric("Expenses", f"{s['expenses']:,.2f}")
    c3.metric("Balance", f"{s['balance']:,.2f}")
    budget = st.sidebar.number_input("Monthly budget (0 = off)", min_value=0.0, step=500.0)
    if budget:
        msg = budget_status(df, m, budget)[1]
        (st.warning if msg else st.success)(msg or "Within budget")
    left, right = st.columns(2)
    cats = category_spending(df, m)
    left.subheader("Spending by category")
    left.bar_chart(cats) if len(cats) else left.info("No expenses this month")
    right.subheader("Monthly spending trend")
    right.line_chart(monthly_trend(df)) if len(df) else right.info("No data yet")

elif page == "Add":
    st.title("Add transaction")
    if (t := form(key="add")):
        st.success(f"Added (id {db.add(t)})")

elif page == "Manage":
    st.title("Edit / delete")
    st.dataframe(df, use_container_width=True, hide_index=True)
    if len(df):
        tid = int(st.selectbox("Transaction id", df["id"]))
        if (t := form(db.get(tid), key="edit")):
            db.update(tid, t); st.success("Updated"); st.rerun()
        if st.button("Delete this transaction"):
            db.delete(tid); st.rerun()

else:
    st.title("Import / Export")
    st.download_button("Download CSV", df.to_csv(index=False), "transactions.csv", "text/csv")
    up = st.file_uploader("Import CSV", type="csv")
    if up and st.button("Import"):
        with tempfile.NamedTemporaryFile("wb", suffix=".csv", delete=False) as f:
            f.write(up.getvalue())
        ok, errs = db.import_csv(f.name)
        st.success(f"Imported {ok} rows, skipped {len(errs)}")
        for line, e in errs:
            st.warning(f"Line {line}: {e}")