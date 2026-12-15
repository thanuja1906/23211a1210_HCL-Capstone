
from pyspark.sql.functions import (
    col, sum, count, countDistinct, avg, desc, rank
)
from pyspark.sql.window import Window


def run_analytics(sales):

    # Analyze completed orders only
    delivered = sales.filter(col("order_status") == "delivered")

    print("\n========== E-COMMERCE ANALYTICS ==========")

    # 1. Overall sales
    print("\n1. OVERALL SALES")
    delivered.agg(
        countDistinct("order_id").alias("total_orders"),
        countDistinct("customer_id").alias("total_customers"),
        sum("price").alias("total_revenue"),
        sum("freight_value").alias("total_freight")
    ).show(truncate=False)

    # 2. Monthly revenue
    monthly = (
        delivered.groupBy("order_month")
        .agg(
            sum("price").alias("monthly_revenue"),
            countDistinct("order_id").alias("total_orders")
        )
        .orderBy("order_month")
    )

    print("\n2. MONTHLY REVENUE")
    monthly.show(30, truncate=False)

    # 3. Top product categories
    categories = (
        delivered.groupBy("category")
        .agg(
            sum("price").alias("total_revenue"),
            count("*").alias("items_sold")
        )
        .orderBy(desc("total_revenue"))
    )

    print("\n3. TOP PRODUCT CATEGORIES")
    categories.show(10, truncate=False)

    # 4. Top products
    products = (
        delivered.groupBy("product_id", "category")
        .agg(
            sum("price").alias("total_revenue"),
            count("*").alias("items_sold")
        )
        .orderBy(desc("total_revenue"))
    )

    print("\n4. TOP 10 PRODUCTS")
    products.show(10, truncate=False)

    # 5. Customer spending
    customers = (
        delivered.groupBy("customer_id", "customer_state")
        .agg(
            sum("price").alias("total_spent"),
            countDistinct("order_id").alias("orders_placed")
        )
        .orderBy(desc("total_spent"))
    )

    print("\n5. TOP 10 CUSTOMERS")
    customers.show(10, truncate=False)

    # 6. Window function: rank products within categories
    window_spec = Window.partitionBy("category").orderBy(
        desc("total_revenue")
    )

    ranked_products = (
        products.withColumn(
            "category_rank", rank().over(window_spec)
        )
    )

    print("\n6. PRODUCT RANKING WITH WINDOW FUNCTION")
    ranked_products.filter(
        col("category_rank") <= 3
    ).orderBy("category", "category_rank").show(
        50, truncate=False
    )

    return {
        "monthly_revenue": monthly,
        "category_revenue": categories,
        "top_products": products,
        "customer_spending": customers,
        "ranked_products": ranked_products
    }


def run_spark_sql(sales):

    print("\n========== SPARK SQL ANALYSIS ==========")

    sales.createOrReplaceTempView("ecommerce_sales")

    queries = {
        "Revenue by order status": """
            SELECT order_status,
                   ROUND(SUM(price), 2) AS revenue,
                   COUNT(DISTINCT order_id) AS orders
            FROM ecommerce_sales
            GROUP BY order_status
            ORDER BY revenue DESC
        """,

        "Revenue by state": """
            SELECT customer_state,
                   ROUND(SUM(price), 2) AS revenue
            FROM ecommerce_sales
            WHERE order_status = 'delivered'
            GROUP BY customer_state
            ORDER BY revenue DESC
        """,

        "Average product price by category": """
            SELECT category,
                   ROUND(AVG(price), 2) AS average_price
            FROM ecommerce_sales
            GROUP BY category
            ORDER BY average_price DESC
        """
    }

    for title, query in queries.items():
        print(f"\n{title}")
        sales.sparkSession.sql(query).show(15, truncate=False)



from pathlib import Path

def export_results(sales, results):
    root = Path(__file__).resolve().parents[1]

    processed_dir = root / "data" / "processed"
    output_dir = root / "outputs"

    processed_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    print("\nExporting sales dataset...")
    sales_pd = sales.toPandas()

    sales_pd.to_csv(processed_dir / "sales.csv", index=False)
    sales_pd.to_parquet(processed_dir / "sales.parquet", index=False)

    print("Saved: sales.csv and sales.parquet")

    print("\nExporting analytics results...")
    for name, df in results.items():
        pandas_df = df.toPandas()

        pandas_df.to_csv(output_dir / f"{name}.csv", index=False)
        pandas_df.to_parquet(output_dir / f"{name}.parquet", index=False)

        print(f"Saved: {name}.csv and {name}.parquet")

    print("\nAll CSV and Parquet files exported successfully!")
