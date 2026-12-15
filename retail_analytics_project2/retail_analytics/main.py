"""
Retail Sales and Inventory Analysis - menu-driven application.
  python main.py                 (database: retail.db, log: logs/retail.log)
  python main.py --db other.db
"""
import argparse
import os

from analytics import (inventory_value, low_stock, monthly_revenue, revenue_by_category,
                       revenue_by_product, sales_summary, top_products, unsold_products)
from charts import monthly_sales_chart, top_products_chart
from data_loader import load_products, load_sales
from logging_config import setup_logging
from models import (Product, Sale, ValidationError, clean_id, clean_text, parse_date, parse_discount,
                    parse_int, parse_price)
from repository import (DuplicateProduct, DuplicateSale, InsufficientStock, ProductInUse,
                        ProductNotFound, RetailRepository, UnknownProduct)
from report import build_report

MENU = """
============== RETAIL SALES & INVENTORY ==============
  1. Load products (CSV/JSON)      8. Sales summary
  2. Load sales (CSV/JSON)         9. Revenue by product / top sellers
  3. Add product                  10. Monthly revenue
  4. Search product               11. Low-stock alert
  5. Update product               12. Save charts (PNG)
  6. Record a sale                13. Generate report + export low stock
  7. View products                 0. Exit
======================================================
"""


def ask(prompt, parser=None, allow_blank=False):
    """Prompt until valid input. 'cancel' aborts (returns None)."""
    while True:
        try:
            raw = input(f"{prompt} (or 'cancel'): ")
        except EOFError:
            return None
        if raw.strip().lower() == "cancel":
            return None
        if allow_blank and raw.strip() == "":
            return ""
        if parser is None:
            return raw
        try:
            return parser(raw)
        except ValidationError as e:
            print(f"  ! {e}")


def table(df, money=()):
    if df.empty:
        print("  (no records)")
        return
    out = df.copy()
    for c in money:
        out[c] = out[c].map("{:,.2f}".format)
    print(out.to_string(index=False))


# ------------------------------------------------------------------ actions
def do_load(repo, kind):
    path = ask(f"Path to {kind} file, e.g. data/{kind}.csv")
    if path is None:
        return
    loader = load_products if kind == "products" else load_sales
    print(loader(path.strip().strip('"'), repo))
    print("  (details of skipped records are in logs/retail.log)")


def add_product(repo):
    pid = ask("Product ID", lambda v: clean_id(v, "Product ID"))
    if pid is None:
        return
    if repo.product_exists(pid):
        print(f"  ! Product {pid} already exists.")
        return
    name = ask("Name", lambda v: clean_text(v, "Product name"))
    cat = name and ask("Category", lambda v: clean_text(v, "Category", max_len=40))
    price = cat and ask("Price", parse_price)
    stock = price and ask("Stock quantity", lambda v: parse_int(v, "Stock", 0))
    if stock is None or None in (name, cat, price):
        return
    reorder = ask("Reorder level [10]", lambda v: parse_int(v, "Reorder level", 0), allow_blank=True)
    supplier = ask("Supplier (optional)", lambda v: clean_text(v, "Supplier", required=False, max_len=60), allow_blank=True)
    if reorder is None or supplier is None:
        return
    try:
        repo.add_product(Product(pid, name, cat, price, stock, reorder or 10, supplier))
        print("  Product added.")
    except (ValidationError, DuplicateProduct) as e:
        print(f"  ! {e}")


def show_product(p):
    print(f"  {p.product_id} | {p.name} | {p.category} | price {p.price:,.2f} | stock {p.stock} "
          f"(reorder at {p.reorder_level}) | supplier {p.supplier or '-'}")


def search_product(repo):
    term = ask("Search by ID, name, category or supplier")
    if term is None:
        return
    hits = repo.search_products(term)
    if not hits:
        print("  No matching product.")
    for p in hits[:15]:
        show_product(p)
    if len(hits) > 15:
        print(f"  ... {len(hits) - 15} more; refine your search.")


def update_product(repo):
    pid = ask("Product ID to update", lambda v: clean_id(v, "Product ID"))
    if pid is None:
        return
    try:
        cur = repo.get_product(pid)
    except ProductNotFound as e:
        print(f"  ! {e}")
        return
    show_product(cur)
    print("  Press Enter to keep the current value.")
    changes = {}
    fields = [("name", "Name", lambda v: clean_text(v, "Product name")),
              ("category", "Category", lambda v: clean_text(v, "Category", max_len=40)),
              ("price", "Price", parse_price),
              ("stock", "Stock", lambda v: parse_int(v, "Stock", 0)),
              ("reorder_level", "Reorder level", lambda v: parse_int(v, "Reorder level", 0)),
              ("supplier", "Supplier", lambda v: clean_text(v, "Supplier", required=False, max_len=60))]
    for key, label, parser in fields:
        v = ask(f"{label} [{getattr(cur, key)}]", parser, allow_blank=True)
        if v is None:
            return
        if v != "":
            changes[key] = v
    try:
        show_product(repo.update_product(pid, **changes))
        print("  Product updated.")
    except (ValidationError, ProductNotFound) as e:
        print(f"  ! {e}")


def record_sale(repo):
    pid = ask("Product ID", lambda v: clean_id(v, "Product ID"))
    if pid is None:
        return
    try:
        p = repo.get_product(pid)
    except ProductNotFound as e:
        print(f"  ! {e}")
        return
    show_product(p)
    qty = ask("Quantity", lambda v: parse_int(v, "Quantity", 1))
    if qty is None:
        return
    when = ask("Sale date YYYY-MM-DD", parse_date)
    if when is None:
        return
    disc = ask("Discount % [0]", parse_discount, allow_blank=True)
    if disc is None:
        return
    try:
        sale = Sale(repo.next_sale_id(), pid, qty, when, discount_pct=disc or 0)
        repo.add_sale(sale, reduce_stock=True)
        total = qty * p.price * (1 - (disc or 0) / 100)
        print(f"  Sale {sale.sale_id} recorded. Amount {total:,.2f}. Stock left: {repo.get_product(pid).stock}")
    except (ValidationError, InsufficientStock, UnknownProduct, DuplicateSale) as e:
        print(f"  ! {e}")


def view_products(repo):
    table(repo.products_df(), money=("price",))


def summary(repo):
    s = sales_summary(repo.sales_df())
    if not s["orders"]:
        print("  No sales recorded yet.")
        return
    print(f"\n  Period {s['first_date']} to {s['last_date']}")
    print(f"  Orders {s['orders']}   Units sold {s['units']}")
    print(f"  Gross {s['gross']:,.2f}   Discounts {s['discount']:,.2f}   NET REVENUE {s['net']:,.2f}")
    print(f"  Average order value {s['avg_order']:,.2f}")
    print("\n  Revenue by category:")
    table(revenue_by_category(repo.sales_df()), money=("revenue",))


def products_report(repo):
    sales = repo.sales_df()
    n = ask("How many top products [5]", lambda v: parse_int(v, "Number", 1), allow_blank=True)
    if n is None:
        return
    n = n or 5
    print(f"\n  Top {n} by revenue:")
    table(top_products(sales, n)[["product_id", "product_name", "units", "revenue"]], money=("revenue",))
    print(f"\n  Top {n} by units sold:")
    table(top_products(sales, n, "units")[["product_id", "product_name", "units", "revenue"]], money=("revenue",))
    never = unsold_products(repo.products_df(), sales)
    print(f"\n  Products never sold: {len(never)}")


def monthly(repo):
    sales = repo.sales_df()
    if sales.empty:
        print("  No sales recorded yet.")
        return
    table(monthly_revenue(sales), money=("revenue",))


def low_stock_alert(repo):
    raw = ask("Reorder level to check (Enter = each product's own level)", lambda v: parse_int(v, "Reorder level", 0), allow_blank=True)
    if raw is None:
        return
    low = low_stock(repo.products_df(), None if raw == "" else raw)
    print(f"\n  {len(low)} product(s) below the reorder level:")
    table(low[["product_id", "name", "stock", "reorder_at", "shortfall", "supplier"]])


def save_charts(repo):
    sales = repo.sales_df()
    if sales.empty:
        print("  No sales to chart.")
        return
    os.makedirs("charts", exist_ok=True)
    monthly_sales_chart(sales, "charts/monthly_sales.png")
    top_products_chart(sales, 5, "revenue", "charts/top_products.png")
    print("  Saved charts/monthly_sales.png and charts/top_products.png")


def generate_report(repo):
    raw = ask("Reorder level for the report (Enter = each product's own)", lambda v: parse_int(v, "Reorder level", 0), allow_blank=True)
    if raw is None:
        return
    threshold = None if raw == "" else raw
    os.makedirs("reports", exist_ok=True)
    products, sales = repo.products_df(), repo.sales_df()
    with open("reports/sales_inventory_report.md", "w", encoding="utf-8") as f:
        f.write(build_report(products, sales, threshold))
    low_stock(products, threshold).to_csv("reports/low_stock.csv", index=False)
    print("  Saved reports/sales_inventory_report.md and reports/low_stock.csv")


def run(repo):
    actions = {"1": lambda: do_load(repo, "products"), "2": lambda: do_load(repo, "sales"),
               "3": lambda: add_product(repo), "4": lambda: search_product(repo),
               "5": lambda: update_product(repo), "6": lambda: record_sale(repo),
               "7": lambda: view_products(repo), "8": lambda: summary(repo),
               "9": lambda: products_report(repo), "10": lambda: monthly(repo),
               "11": lambda: low_stock_alert(repo), "12": lambda: save_charts(repo),
               "13": lambda: generate_report(repo)}
    while True:
        print(MENU)
        try:
            choice = input("Choose an option: ").strip()
        except EOFError:
            break
        if choice == "0":
            print("Goodbye.")
            break
        if choice in actions:
            actions[choice]()
        else:
            print("Invalid choice. Please enter a number from the menu.")


def main():
    ap = argparse.ArgumentParser(description="Retail Sales and Inventory Analysis")
    ap.add_argument("--db", default="retail.db")
    args = ap.parse_args()
    setup_logging()
    run(RetailRepository(args.db))


if __name__ == "__main__":
    main()
