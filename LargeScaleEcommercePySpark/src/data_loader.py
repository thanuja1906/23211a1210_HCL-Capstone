
from pathlib import Path
from pyspark.sql import SparkSession


ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data" / "raw"


def create_spark_session():
    return (
        SparkSession.builder
        .appName("LargeScaleEcommerceAnalysis")
        .master("local[*]")
        .config("spark.sql.shuffle.partitions", "8")
        .getOrCreate()
    )


def load_datasets(spark):
    files = {
        "customers": "olist_customers_dataset.csv",
        "geolocation": "olist_geolocation_dataset.csv",
        "orders": "olist_orders_dataset.csv",
        "order_items": "olist_order_items_dataset.csv",
        "payments": "olist_order_payments_dataset.csv",
        "reviews": "olist_order_reviews_dataset.csv",
        "products": "olist_products_dataset.csv",
        "sellers": "olist_sellers_dataset.csv",
        "category_translation": "product_category_name_translation.csv"
    }

    datasets = {}

    for name, filename in files.items():
        path = str(DATA_DIR / filename)

        df = (
            spark.read
            .option("header", True)
            .option("inferSchema", True)
            .option("mode", "DROPMALFORMED")
            .csv(path)
        )

        datasets[name] = df

    return datasets


def display_dataset_summary(datasets):
    print("\n========== DATASET SUMMARY ==========")

    for name, df in datasets.items():
        print(f"\nDataset: {name}")
        print(f"Rows: {df.count()}")
        print(f"Columns: {len(df.columns)}")
        print("Schema:")
        df.printSchema()
