
from pyspark.sql.functions import (
    col, coalesce, lit, date_format
)


def create_sales_dataset(datasets):

    orders = datasets["orders"].alias("o")
    items = datasets["order_items"].alias("i")
    customers = datasets["customers"].alias("c")
    products = datasets["products"].alias("p")
    categories = datasets["category_translation"].alias("t")

    # Join orders with order items
    sales = orders.join(
        items,
        col("o.order_id") == col("i.order_id"),
        "inner"
    )

    # Join customer details
    sales = sales.join(
        customers,
        col("o.customer_id") == col("c.customer_id"),
        "left"
    )

    # Join product details
    sales = sales.join(
        products,
        col("i.product_id") == col("p.product_id"),
        "left"
    )

    # Join English category names
    sales = sales.join(
        categories,
        col("p.product_category_name") ==
        col("t.product_category_name"),
        "left"
    )

    sales = sales.select(
        col("o.order_id"),
        col("o.customer_id"),
        col("i.product_id"),
        col("i.seller_id"),
        col("o.order_status"),
        col("o.order_purchase_timestamp"),
        col("c.customer_city"),
        col("c.customer_state"),
        col("p.product_category_name"),
        coalesce(
            col("t.product_category_name_english"),
            col("p.product_category_name"),
            lit("unknown")
        ).alias("category"),
        col("i.price"),
        col("i.freight_value"),
        (col("i.price") + col("i.freight_value")).alias("total_item_value")
    )

    # Add month for time-based analysis
    sales = sales.withColumn(
        "order_month",
        date_format(col("order_purchase_timestamp"), "yyyy-MM")
    )

    return sales


def display_sales_summary(sales):

    print("\n========== SALES DATASET ==========")

    print("Total records:", sales.count())
    print("Total columns:", len(sales.columns))

    print("\nSales dataset schema:")
    sales.printSchema()

    print("\nSample records:")
    sales.show(10, truncate=False)
