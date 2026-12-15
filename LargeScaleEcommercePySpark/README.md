# Large-Scale E-Commerce Data Analysis Using PySpark

## Overview
A Big Data analytics project developed using Apache PySpark to process and analyze large-scale e-commerce transaction data. This project uses the Brazilian E-Commerce Public Dataset by Olist to discover sales trends, customer purchasing patterns, and product performance.

## Objectives
- Process large-scale datasets using Apache Spark.
- Perform data cleaning and transformation.
- Analyze sales and customer behavior.
- Execute analytical queries using Spark SQL.
- Apply window functions for product ranking.
- Generate CSV, Parquet, and visualization outputs.

## Technology Stack
- Python 3.11
- Apache Spark / PySpark 3.5.6
- Pandas
- PyArrow
- Matplotlib
- Pytest

## Dataset
**Olist Brazilian E-Commerce Public Dataset**

Dataset link: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Nine datasets are used:
1. Customers
2. Geolocation
3. Orders
4. Order Items
5. Order Payments
6. Order Reviews
7. Products
8. Sellers
9. Product Category Translation

## Key Features

### 1. Data Loading
Loads multiple CSV datasets using PySpark.

### 2. Data Cleaning
Removes duplicates, handles invalid records, and validates data.

### 3. Data Transformation
Joins orders, customers, products, order items, and category translation datasets to create a unified sales dataset.

### 4. Data Analytics
- Overall sales and revenue analysis
- Monthly revenue trends
- Top-performing product categories
- Top 10 products by revenue
- Top 10 customers by spending
- Product ranking within categories using window functions

### 5. Spark SQL
Performs SQL-based analysis:
- Revenue by order status
- Revenue by customer state
- Average product price by category

### 6. Data Export and Visualization
Exports analytical results in CSV and Parquet formats and generates charts using Matplotlib.

## Key Results
- Delivered orders analyzed: **96,478**
- Sales records generated: **112,650**
- Product revenue: **R$13.22 million**
- Freight value: **R$2.20 million**
- Top revenue-generating category: **Health & Beauty**
- Highest-revenue customer state: **São Paulo (SP)**

## Project Structure
```text
LargeScaleEcommercePySpark/
├── data/
│   ├── raw/
│   └── processed/
├── src/
│   ├── data_loader.py
│   ├── data_cleaner.py
│   ├── data_transformer.py
│   ├── analytics.py
│   └── main.py
├── outputs/
│   └── charts/
├── tests/
│   └── test_pipeline.py
├── queries/
├── logs/
├── requirements.txt
└── README.md
```

## Installation

Install dependencies:

```bash
pip install -r requirements.txt
```

## Execution

Run the complete pipeline:

```bash
python src/main.py
```

## Run Tests

```bash
python -m pytest tests/test_pipeline.py -v
```

**Test Status:** All 5 automated tests passed.

## Output
- Processed sales dataset in CSV and Parquet formats.
- Monthly revenue analysis.
- Category revenue analysis.
- Top products analysis.
- Customer spending analysis.
- Ranked products analysis.
- Analytical charts.

## Author
Thanuja Apuri

- GitHub: [@thanuja1906](https://github.com/thanuja1906)

Project: Large-Scale E-Commerce Data Analysis Using PySpark
