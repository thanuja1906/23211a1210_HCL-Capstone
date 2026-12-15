"""Matplotlib charts (return Figures; optionally saved as PNG)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from analytics import monthly_revenue, top_products

NAVY, TEAL, AMBER, RED = "#1F3A5F", "#1A8F8F", "#E8A33D", "#D1495B"


def _finish(fig, path):
    fig.tight_layout()
    if path:
        fig.savefig(path, dpi=150)
    return fig


def monthly_sales_chart(sales, path=None):
    if sales.empty:
        raise ValueError("No sales data to chart.")
    m = monthly_revenue(sales)
    fig, ax = plt.subplots(figsize=(7.5, 4))
    colors = [RED if r == 0 else TEAL for r in m["revenue"]]
    bars = ax.bar(m["month"], m["revenue"], color=colors)
    for bar, v in zip(bars, m["revenue"]):
        ax.annotate("no sales" if v == 0 else f"{v:,.0f}", (bar.get_x() + bar.get_width() / 2, v), ha="center",
                    va="bottom", fontsize=8, color=RED if v == 0 else NAVY, xytext=(0, 2), textcoords="offset points")
    ax.set_title("Monthly revenue", color=NAVY, fontweight="bold")
    ax.set_ylabel("Revenue")
    ax.tick_params(axis="x", rotation=30)
    ax.spines[["top", "right"]].set_visible(False)
    return _finish(fig, path)


def top_products_chart(sales, n=5, by="revenue", path=None):
    if sales.empty:
        raise ValueError("No sales data to chart.")
    t = top_products(sales, n, by).iloc[::-1]
    fig, ax = plt.subplots(figsize=(7.5, 4))
    bars = ax.barh(t["product_name"], t[by], color=NAVY)
    ax.bar_label(bars, fmt="{:,.0f}", padding=3, fontsize=8)
    ax.set_title(f"Top {len(t)} products by {by}", color=NAVY, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    return _finish(fig, path)
