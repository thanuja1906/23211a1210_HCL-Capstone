
from data_loader import create_spark_session, load_datasets
from data_cleaner import clean_datasets
from data_transformer import create_sales_dataset
from analytics import run_analytics, run_spark_sql, export_results


def main():
    spark = create_spark_session()
    spark.sparkContext.setLogLevel("ERROR")

    try:
        print("\nLoading datasets...")
        datasets = load_datasets(spark)

        print("\nCleaning datasets...")
        cleaned = clean_datasets(datasets)

        print("\nTransforming datasets...")
        sales = create_sales_dataset(cleaned).cache()

        print("\nRunning analytics...")
        results = run_analytics(sales)

        print("\nRunning Spark SQL...")
        run_spark_sql(sales)

        print("\nExporting results...")
        export_results(sales, results)

        print("\nPROJECT EXECUTED SUCCESSFULLY!")

        sales.unpersist()

    finally:
        spark.stop()


if __name__ == "__main__":
    main()
