"""
Retail Sales and Inventory Analysis - Streamlit interface
Run:  streamlit run streamlit_app.py
Uses the same modules, retail.db and logs/retail.log as the menu application (main.py).
"""
import os
import tempfile
from datetime import date

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from analytics import (inventory_value, low_stock, monthly_revenue, revenue_by_category,
                       sales_summary, top_products, unsold_products)
from charts import monthly_sales_chart, top_products_chart
from data_loader import load_products, load_sales
from logging_config import LOG_FILE, setup_logging
from models import Product, Sale, ValidationError
from repository import (DuplicateProduct, DuplicateSale, InsufficientStock, ProductInUse,
                        ProductNotFound, RetailRepository, UnknownProduct)
from report import build_report

DB = os.environ.get("RETAIL_DB", "retail.db")
setup_logging()
repo = RetailRepository(DB)

st.set_page_config(page_title="Retail Analytics", page_icon="🛒", layout="wide")
st.markdown("""
<style>
.block-container {padding-top: 3.2rem; max-width: 1280px;}
.hero {background: linear-gradient(120deg,#1F3A5F 0%,#1A8F8F 100%); padding: 1.4rem 1.8rem;
       border-radius: 16px; color: white; margin-bottom: 1.2rem;}
.hero h1 {color: white; margin: 0; font-size: 1.9rem;}
.hero p {margin: .25rem 0 0; opacity: .88;}
div[data-testid="stMetric"] {background: white; border: 1px solid #E3E8EE; border-left: 5px solid #1A8F8F;
       padding: .8rem 1rem; border-radius: 12px; box-shadow: 0 1px 3px rgba(20,30,50,.06);}
div[data-testid="stMetricValue"] {color: #1F3A5F;}
.card {background: white; border: 1px solid #E3E8EE; border-radius: 14px; padding: 1rem 1.2rem;
       box-shadow: 0 1px 3px rgba(20,30,50,.06); margin-bottom: .6rem;}
.card h4 {margin: 0 0 .3rem; color: #1F3A5F;}
.alert {background:#FCEFD6; border:1px solid #F0D6A4; border-radius: 12px; padding: .8rem 1rem; color:#6B4710;}
.badge {display:inline-block; padding: 2px 10px; border-radius: 999px; font-size: .78rem; font-weight: 600;}
.b-red {background:#FBE3E6; color:#A12B3C;} .b-green {background:#DDF3EC; color:#14705A;}
section[data-testid="stSidebar"] {background: #FFFFFF; border-right: 1px solid #E3E8EE;}
</style>
""", unsafe_allow_html=True)


def hero(title, sub):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{sub}</p></div>', unsafe_allow_html=True)


def show_fig(fig):
    st.pyplot(fig)
    plt.close(fig)


def show_report(rep):
    if not rep.ok:
        st.error(f"{os.path.basename(rep.source)}: {rep.fatal}")
        return
    if rep.added:
        st.success(f"{os.path.basename(rep.source)}: {rep.added} record(s) loaded.")
    if rep.skipped:
        st.warning(f"{rep.skipped} record(s) skipped (also written to the log).")
        with st.expander("See skipped records", expanded=not rep.added):
            for e in rep.errors:
                st.write("• " + e)


def load_sample_data():
    reports = [load_products("data/products.csv", repo), load_products("data/products.json", repo),
               load_sales("data/sales.csv", repo), load_sales("data/sales.json", repo)]
    return reports


def save_upload(upload):
    suffix = os.path.splitext(upload.name)[1]
    with tempfile.NamedTemporaryFile("wb", suffix=suffix, delete=False) as tmp:
        tmp.write(upload.getvalue())
    return tmp.name


n_products, n_sales = repo.counts()
with st.sidebar:
    st.markdown("### 🛒 Retail Analytics")
    st.caption("Sales and inventory analysis")
    page = st.radio("Navigate", ["📊 Dashboard", "📦 Products", "🧾 Sales", "🏬 Inventory",
                                 "📥 Import Data", "📄 Reports & Log"], label_visibility="collapsed")
    st.divider()
    st.caption(f"{n_products} products | {n_sales} sales")

products = repo.products_df()
sales = repo.sales_df()

# ================================================================== DASHBOARD
if page.endswith("Dashboard"):
    hero("Sales Dashboard", "Revenue, best sellers and stock alerts at a glance")
    if sales.empty:
        st.info("No sales yet. Import your files on the Import Data page, or load the sample data.")
        if st.button("Load sample data", type="primary"):
            load_sample_data()
            st.rerun()
        st.stop()
    s = sales_summary(sales)
    low = low_stock(products)
    c = st.columns(5)
    c[0].metric("Net revenue", f"{s['net']:,.0f}")
    c[1].metric("Orders", f"{s['orders']:,}")
    c[2].metric("Units sold", f"{s['units']:,}")
    c[3].metric("Avg order value", f"{s['avg_order']:,.0f}")
    c[4].metric("Low-stock products", len(low))
    st.caption(f"Period: {s['first_date']} to {s['last_date']} | Discounts given: {s['discount']:,.2f}")
    l, r = st.columns(2)
    with l:
        show_fig(monthly_sales_chart(sales))
        zero = monthly_revenue(sales)
        zero = zero[zero["revenue"] == 0]["month"].tolist()
        if zero:
            st.caption("Months with no sales: " + ", ".join(zero))
    with r:
        by = st.radio("Rank top products by", ["revenue", "units"], horizontal=True)
        show_fig(top_products_chart(sales, 5, by))
    l, r = st.columns([3, 2])
    with l:
        st.subheader("Revenue by category")
        st.dataframe(revenue_by_category(sales), hide_index=True, width="stretch", column_config={
            "category": "Category", "units": "Units", "revenue": st.column_config.NumberColumn("Revenue", format="%.2f"),
            "share_pct": st.column_config.ProgressColumn("Share", format="%.1f%%", min_value=0, max_value=100)})
    with r:
        st.subheader("Stock alert")
        if low.empty:
            st.success("All products are above their reorder level.")
        else:
            names = ", ".join(low["name"].head(5))
            more = f" and {len(low) - 5} more" if len(low) > 5 else ""
            st.markdown(f'<div class="alert"><b>{len(low)} product(s)</b> are below their reorder level:<br>{names}{more}</div>',
                        unsafe_allow_html=True)

# ================================================================== PRODUCTS
elif page.endswith("Products"):
    hero("Products", "Search, add, update and delete products")
    t_view, t_add, t_upd, t_del = st.tabs(["🔎 Browse", "➕ Add", "✏️ Update", "🗑 Delete"])
    with t_view:
        f = st.columns([3, 2])
        q = f[0].text_input("Search by ID, name, category or supplier")
        cats = f[1].multiselect("Category", sorted(products["category"].unique()))
        v = pd.DataFrame([p.to_dict() for p in repo.search_products(q)]) if q.strip() else products
        if cats and not v.empty:
            v = v[v["category"].isin(cats)]
        st.caption(f"{len(v)} product(s)")
        st.dataframe(v, hide_index=True, width="stretch", height=380, column_config={
            "price": st.column_config.NumberColumn("Price", format="%.2f"),
            "reorder_level": "Reorder level"})
    with t_add:
        with st.form("add_product"):
            a = st.columns(3)
            pid = a[0].text_input("Product ID", placeholder="e.g. P201")
            name = a[1].text_input("Name")
            cat = a[2].text_input("Category")
            b = st.columns(4)
            price = b[0].number_input("Price", min_value=0.0, value=None, step=1.0, placeholder="required")
            stock = b[1].number_input("Stock", min_value=0, value=0, step=1)
            reorder = b[2].number_input("Reorder level", min_value=0, value=10, step=1)
            supplier = b[3].text_input("Supplier (optional)")
            go = st.form_submit_button("Add product", type="primary")
        if go:
            try:
                repo.add_product(Product(pid, name, cat, price, stock, reorder, supplier))
                st.success(f"Product {pid.strip().upper()} added.")
            except (ValidationError, DuplicateProduct) as e:
                st.error(str(e))
    with t_upd:
        if products.empty:
            st.info("No products yet.")
        else:
            pick = st.selectbox("Product", products["product_id"].tolist(), key="upd_pick",
                                format_func=lambda x: f"{x} - {products.loc[products['product_id'] == x, 'name'].iloc[0]}")
            cur = repo.get_product(pick)
            with st.form(f"upd_{pick}"):
                a = st.columns(3)
                n_name = a[0].text_input("Name", value=cur.name)
                n_cat = a[1].text_input("Category", value=cur.category)
                n_sup = a[2].text_input("Supplier", value=cur.supplier)
                b = st.columns(3)
                n_price = b[0].number_input("Price", min_value=0.0, value=float(cur.price), step=1.0)
                n_stock = b[1].number_input("Stock", min_value=0, value=int(cur.stock), step=1)
                n_re = b[2].number_input("Reorder level", min_value=0, value=int(cur.reorder_level), step=1)
                go = st.form_submit_button("Save changes", type="primary")
            if go:
                try:
                    repo.update_product(pick, name=n_name, category=n_cat, supplier=n_sup, price=n_price,
                                        stock=n_stock, reorder_level=n_re)
                    st.success(f"Product {pick} updated.")
                except (ValidationError, ProductNotFound) as e:
                    st.error(str(e))
    with t_del:
        if products.empty:
            st.info("No products yet.")
        else:
            dpick = st.selectbox("Product to delete", products["product_id"].tolist(), key="del_pick")
            sure = st.checkbox("I understand this cannot be undone")
            if st.button("Delete product", disabled=not sure):
                try:
                    repo.delete_product(dpick)
                    st.success(f"Product {dpick} deleted.")
                    st.rerun()
                except (ProductInUse, ProductNotFound) as e:
                    st.error(str(e))

# ================================================================== SALES
elif page.endswith("Sales"):
    hero("Sales", "Record a sale (stock is reduced automatically) and browse the history")
    t_new, t_hist = st.tabs(["➕ Record a sale", "🧾 Sales history"])
    with t_new:
        if products.empty:
            st.info("Add or import products first.")
        else:
            with st.form("new_sale"):
                a = st.columns([3, 1, 2, 2])
                pid = a[0].selectbox("Product", products["product_id"].tolist(),
                                     format_func=lambda x: "{} - {} (stock {})".format(
                                         x, products.loc[products["product_id"] == x, "name"].iloc[0],
                                         int(products.loc[products["product_id"] == x, "stock"].iloc[0])))
                qty = a[1].number_input("Quantity", min_value=1, value=1, step=1)
                when = a[2].date_input("Sale date", value=date.today())
                disc = a[3].slider("Discount %", 0, 50, 0)
                go = st.form_submit_button("Record sale", type="primary")
            if go:
                try:
                    sale = Sale(repo.next_sale_id(), pid, qty, when.isoformat(), discount_pct=disc)
                    repo.add_sale(sale, reduce_stock=True)
                    price = float(products.loc[products["product_id"] == pid, "price"].iloc[0])
                    st.success(f"Sale {sale.sale_id} recorded: {qty * price * (1 - disc / 100):,.2f}. "
                               f"Stock left: {repo.get_product(pid).stock}.")
                except (ValidationError, InsufficientStock, UnknownProduct, DuplicateSale) as e:
                    st.error(str(e))
    with t_hist:
        if sales.empty:
            st.info("No sales recorded yet.")
        else:
            f = st.columns([2, 3])
            lo, hi = sales["sale_date"].min().date(), sales["sale_date"].max().date()
            rng = f[0].date_input("Date range", value=(lo, hi), min_value=lo, max_value=hi)
            chosen = f[1].multiselect("Product", sorted(sales["product_name"].unique()))
            v = sales
            if isinstance(rng, tuple) and len(rng) == 2:
                v = v[(v["sale_date"].dt.date >= rng[0]) & (v["sale_date"].dt.date <= rng[1])]
            if chosen:
                v = v[v["product_name"].isin(chosen)]
            m = st.columns(3)
            m[0].metric("Sales shown", len(v))
            m[1].metric("Units", int(v["quantity"].sum()))
            m[2].metric("Net revenue", f"{v['revenue'].sum():,.2f}")
            st.dataframe(v.assign(sale_date=v["sale_date"].dt.date), hide_index=True, width="stretch", height=360)
            st.download_button("⬇ Download as CSV", v.to_csv(index=False), "sales_history.csv", "text/csv")

# ================================================================== INVENTORY
elif page.endswith("Inventory"):
    hero("Inventory", "Stock levels, low-stock alerts and stock value")
    if products.empty:
        st.info("No products yet.")
        st.stop()
    mode = st.radio("Reorder level", ["Use each product's own level", "One level for all products"], horizontal=True)
    threshold = None
    if mode.startswith("One"):
        threshold = st.slider("Alert when stock is below", 0, 100, 20)
    low = low_stock(products, threshold)
    c = st.columns(4)
    c[0].metric("Products", len(products))
    c[1].metric("Stock value", f"{inventory_value(products):,.0f}")
    c[2].metric("Below reorder level", len(low))
    c[3].metric("Out of stock", int((products["stock"] == 0).sum()))
    st.subheader("Low-stock products")
    if low.empty:
        st.success("Nothing is below the reorder level.")
    else:
        st.dataframe(low[["product_id", "name", "category", "stock", "reorder_at", "shortfall", "supplier"]],
                     hide_index=True, width="stretch", column_config={
                         "reorder_at": "Reorder level", "shortfall": st.column_config.ProgressColumn(
                             "Shortfall", format="%d", min_value=0, max_value=int(max(low["reorder_at"].max(), 1)))})
        st.download_button("⬇ Export low-stock list (CSV)", low.to_csv(index=False), "low_stock.csv", "text/csv")
    with st.expander("Products that have never sold"):
        st.dataframe(unsold_products(products, sales), hide_index=True, width="stretch")

# ================================================================== IMPORT
elif page.endswith("Import Data"):
    hero("Import Data", "Load products and sales from CSV or JSON. Bad records are skipped and logged")
    l, r = st.columns(2)
    with l:
        st.subheader("Products")
        st.caption("Columns: product_id, name, category, price, stock (optional: reorder_level, supplier)")
        up = st.file_uploader("Products file", type=["csv", "json"], key="up_products")
        if up is not None and st.button("Import products", type="primary"):
            path = save_upload(up)
            show_report(load_products(path, repo))
            os.unlink(path)
    with r:
        st.subheader("Sales")
        st.caption("Columns: sale_id, product_id, quantity, sale_date (optional: unit_price, discount_pct)")
        up = st.file_uploader("Sales file", type=["csv", "json"], key="up_sales")
        if up is not None and st.button("Import sales", type="primary"):
            path = save_upload(up)
            show_report(load_sales(path, repo))
            os.unlink(path)
    st.divider()
    st.subheader("Sample data")
    b = st.columns(2)
    if b[0].button("Load clean sample data (34 products, 715 sales)"):
        for rep in load_sample_data():
            show_report(rep)
    if b[1].button("Load messy sample files (shows error handling)"):
        for rep in [load_products("data/products_messy.csv", repo), load_sales("data/sales_messy.csv", repo)]:
            show_report(rep)

# ================================================================== REPORTS & LOG
else:
    hero("Reports & Log", "Download the sales and inventory report and review processing errors")
    t_rep, t_log = st.tabs(["📄 Report", "📜 Processing log"])
    with t_rep:
        raw = st.number_input("Reorder level for the report (0 = use each product's own level)", min_value=0, value=0, step=1)
        text = build_report(products, sales, None if raw == 0 else int(raw))
        d = st.columns(2)
        d[0].download_button("⬇ Download report (Markdown)", text, "sales_inventory_report.md", "text/markdown", width="stretch")
        d[1].download_button("⬇ Download low-stock list (CSV)",
                             low_stock(products, None if raw == 0 else int(raw)).to_csv(index=False),
                             "low_stock.csv", "text/csv", width="stretch")
        with st.container(border=True):
            st.markdown(text)
    with t_log:
        if not os.path.isfile(LOG_FILE):
            st.info("The log file will appear after the first import or sale.")
        else:
            with open(LOG_FILE, encoding="utf-8") as f:
                lines = f.read().splitlines()
            level = st.radio("Show", ["All", "Warnings and errors only"], horizontal=True)
            if level != "All":
                lines = [ln for ln in lines if "| WARNING" in ln or "| ERROR" in ln]
            st.caption(f"{len(lines)} line(s), newest last. File: {LOG_FILE}")
            st.code("\n".join(lines[-200:]) or "(nothing logged)", language="log")
            st.download_button("⬇ Download log", "\n".join(lines), "retail.log", "text/plain")
