
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "outputs"
CHARTS = OUTPUT / "charts"

CHARTS.mkdir(parents=True, exist_ok=True)

def save_monthly_revenue():
    df = pd.read_csv(OUTPUT / "monthly_revenue.csv")
    df = df.sort_values("order_month")

    plt.figure(figsize=(12, 6))
    plt.plot(df["order_month"], df["monthly_revenue"], marker="o")
    plt.title("Monthly E-Commerce Revenue")
    plt.xlabel("Month")
    plt.ylabel("Revenue (BRL)")
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(CHARTS / "monthly_revenue.png", dpi=300)
    plt.close()

def save_category_revenue():
    df = pd.read_csv(OUTPUT / "category_revenue.csv")
    df = df.nlargest(10, "total_revenue").sort_values("total_revenue")

    plt.figure(figsize=(10, 6))
    plt.barh(df["category"], df["total_revenue"])
    plt.title("Top 10 Product Categories by Revenue")
    plt.xlabel("Revenue (BRL)")
    plt.tight_layout()
    plt.savefig(CHARTS / "category_revenue.png", dpi=300)
    plt.close()

def save_top_products():
    df = pd.read_csv(OUTPUT / "top_products.csv")
    df = df.nlargest(10, "total_revenue").sort_values("total_revenue")

    plt.figure(figsize=(10, 6))
    plt.barh(df["product_id"].str[:12], df["total_revenue"])
    plt.title("Top 10 Products by Revenue")
    plt.xlabel("Revenue (BRL)")
    plt.ylabel("Product ID (first 12 characters)")
    plt.tight_layout()
    plt.savefig(CHARTS / "top_products.png", dpi=300)
    plt.close()

def save_customer_spending():
    df = pd.read_csv(OUTPUT / "customer_spending.csv")
    df = df.nlargest(10, "total_spent").sort_values("total_spent")

    plt.figure(figsize=(10, 6))
    plt.barh(df["customer_id"].str[:12], df["total_spent"])
    plt.title("Top 10 Customers by Spending")
    plt.xlabel("Total Spending (BRL)")
    plt.ylabel("Customer ID (first 12 characters)")
    plt.tight_layout()
    plt.savefig(CHARTS / "customer_spending.png", dpi=300)
    plt.close()

def main():
    print("Generating project visualizations...")

    save_monthly_revenue()
    save_category_revenue()
    save_top_products()
    save_customer_spending()

    print("\nAll 4 visualizations generated successfully!")
    print(f"Charts saved in: {CHARTS}")

if __name__ == "__main__":
    main()
