
from pyspark.sql.functions import col


def clean_datasets(datasets):
    cleaned = {}

    # Customers
    cleaned["customers"] = (
        datasets["customers"]
        .dropDuplicates(["customer_id"])
        .filter(
            col("customer_id").isNotNull()
            & col("customer_unique_id").isNotNull()
        )
    )

    # Orders
    cleaned["orders"] = (
        datasets["orders"]
        .dropDuplicates(["order_id"])
        .filter(
            col("order_id").isNotNull()
            & col("customer_id").isNotNull()
        )
    )

    # Order items
    cleaned["order_items"] = (
        datasets["order_items"]
        .dropDuplicates(["order_id", "order_item_id"])
        .filter(
            col("order_id").isNotNull()
            & col("product_id").isNotNull()
            & col("seller_id").isNotNull()
            & (col("order_item_id") > 0)
            & (col("price") > 0)
            & (col("freight_value") >= 0)
        )
    )

    # Products
    cleaned["products"] = (
        datasets["products"]
        .dropDuplicates(["product_id"])
        .filter(col("product_id").isNotNull())
    )

    # Sellers
    cleaned["sellers"] = (
        datasets["sellers"]
        .dropDuplicates(["seller_id"])
        .filter(col("seller_id").isNotNull())
    )

    # Payments
    cleaned["payments"] = (
        datasets["payments"]
        .dropDuplicates(["order_id", "payment_sequential"])
        .filter(
            col("order_id").isNotNull()
            & col("payment_type").isNotNull()
            & (col("payment_value") >= 0)
        )
    )

    # Reviews
    cleaned["reviews"] = (
        datasets["reviews"]
        .dropDuplicates(["review_id"])
        .withColumn("review_score", col("review_score").cast("integer"))
        .filter(
            col("review_id").isNotNull()
            & col("order_id").isNotNull()
            & col("review_score").between(1, 5)
        )
    )

    # Geolocation
    cleaned["geolocation"] = (
        datasets["geolocation"]
        .dropDuplicates()
        .filter(
            col("geolocation_zip_code_prefix").isNotNull()
            & col("geolocation_lat").between(-90, 90)
            & col("geolocation_lng").between(-180, 180)
        )
    )

    # Category translation
    cleaned["category_translation"] = (
        datasets["category_translation"]
        .dropDuplicates(["product_category_name"])
        .filter(
            col("product_category_name").isNotNull()
            & col("product_category_name_english").isNotNull()
        )
    )

    return cleaned


def display_cleaning_summary(original, cleaned):
    print("\n========== DATA CLEANING SUMMARY ==========")

    for name in original:
        before = original[name].count()
        after = cleaned[name].count()

        print(f"\nDataset: {name}")
        print(f"Before cleaning: {before}")
        print(f"After cleaning:  {after}")
        print(f"Rows removed:    {before - after}")
