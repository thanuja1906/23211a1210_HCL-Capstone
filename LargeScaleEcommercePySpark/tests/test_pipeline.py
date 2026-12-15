import sys
from pathlib import Path

import pytest
from pyspark.sql import SparkSession

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from data_transformer import create_sales_dataset


@pytest.fixture(scope="session")
def spark():
    session = (
        SparkSession.builder
        .appName("EcommercePipelineTests")
        .master("local[2]")
        .config("spark.sql.shuffle.partitions", "2")
        .getOrCreate()
    )
    session.sparkContext.setLogLevel("ERROR")
    yield session
    session.stop()


@pytest.fixture
def sample_datasets(spark):
    return {
        "orders": spark.createDataFrame([
            ("O1", "C1", "delivered", "2018-01-10 10:00:00"),
            ("O2", "C2", "delivered", "2018-02-15 12:00:00")
        ], ["order_id", "customer_id", "order_status",
            "order_purchase_timestamp"]),

        "order_items": spark.createDataFrame([
            ("O1", 1, "P1", "S1", 100.0, 5.0),
            ("O2", 1, "P2", "S1", 200.0, 10.0)
        ], ["order_id", "order_item_id", "product_id",
            "seller_id", "price", "freight_value"]),

        "customers": spark.createDataFrame([
            ("C1", "Hyderabad", "TS"),
            ("C2", "Mumbai", "MH")
        ], ["customer_id", "customer_city", "customer_state"]),

        "products": spark.createDataFrame([
            ("P1", "electronics"),
            ("P2", "books")
        ], ["product_id", "product_category_name"]),

        "category_translation": spark.createDataFrame([
            ("electronics", "electronics"),
            ("books", "books")
        ], ["product_category_name",
            "product_category_name_english"])
    }


def test_sales_dataset_row_count(spark, sample_datasets):
    sales = create_sales_dataset(sample_datasets)
    assert sales.count() == 2


def test_sales_dataset_columns(spark, sample_datasets):
    sales = create_sales_dataset(sample_datasets)

    expected = [
        "order_id", "customer_id", "product_id", "seller_id",
        "order_status", "order_purchase_timestamp",
        "customer_city", "customer_state",
        "product_category_name", "category",
        "price", "freight_value", "total_item_value", "order_month"
    ]

    for column in expected:
        assert column in sales.columns


def test_total_item_value(spark, sample_datasets):
    sales = create_sales_dataset(sample_datasets)

    row = sales.filter(sales.order_id == "O1").first()

    assert row["total_item_value"] == pytest.approx(105.0)


def test_month_extraction(spark, sample_datasets):
    sales = create_sales_dataset(sample_datasets)

    row = sales.filter(sales.order_id == "O1").first()

    assert row["order_month"] == "2018-01"


def test_category_translation(spark, sample_datasets):
    sales = create_sales_dataset(sample_datasets)

    categories = {
        row["category"]
        for row in sales.select("category").distinct().collect()
    }

    assert categories == {"electronics", "books"}
