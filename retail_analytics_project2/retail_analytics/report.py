"""Build the sales and inventory report (Markdown)."""
from datetime import date

from analytics import (inventory_value, low_stock, monthly_revenue, revenue_by_category,
                       sales_summary, top_products, unsold_products)


def md_table(df, formats=None):
    if df.empty:
        return "_none_\n"
    formats = formats or {}
    lines = ["| " + " | ".join(df.columns) + " |", "|" + "|".join("---" for _ in df.columns) + "|"]
    for _, row in df.iterrows():
        cells = [formats.get(c, "{}").format(row[c]) for c in df.columns]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def build_report(products, sales, reorder_threshold=None):
    s = sales_summary(sales)
    low = low_stock(products, reorder_threshold)
    rule = "each product's own reorder level" if reorder_threshold is None else f"a reorder level of {reorder_threshold}"
    out = [f"# Sales and Inventory Report", f"_Generated {date.today().isoformat()}_\n",
           "## 1. Sales summary",
           f"- Period: {s['first_date']} to {s['last_date']}" if s["orders"] else "- No sales recorded.",
           f"- Orders: {s['orders']}   Units sold: {s['units']}",
           f"- Gross revenue: {s['gross']:,.2f}   Discounts given: {s['discount']:,.2f}",
           f"- **Net revenue: {s['net']:,.2f}**   Average order value: {s['avg_order']:,.2f}\n",
           "## 2. Top 5 products by revenue",
           md_table(top_products(sales, 5)[["product_id", "product_name", "units", "revenue"]], {"revenue": "{:,.2f}"}),
           "## 3. Revenue by category",
           md_table(revenue_by_category(sales), {"revenue": "{:,.2f}", "share_pct": "{:.1f}%"}),
           "## 4. Monthly revenue (months without sales are shown as 0)",
           md_table(monthly_revenue(sales), {"revenue": "{:,.2f}"}),
           f"## 5. Low-stock alert ({len(low)} product(s) below {rule})",
           md_table(low[["product_id", "name", "category", "stock", "reorder_at", "shortfall", "supplier"]]),
           "## 6. Inventory",
           f"- Products: {len(products)}   Stock value (at selling price): {inventory_value(products):,.2f}",
           f"- Products with no sales: {len(unsold_products(products, sales))}\n"]
    return "\n".join(out)
