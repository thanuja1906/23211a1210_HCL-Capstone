# Retail Sales and Inventory Analysis
### HCL Capstone Project 2

An end-to-end retail sales and inventory analytics application built using Python, SQLite, Pandas and Streamlit.

The system imports product and sales records from CSV and JSON files, validates data, stores valid records in SQLite, and generates business insights through sales summaries, best-seller rankings, monthly revenue analysis, inventory alerts, charts and reports.

Available through both a menu-driven CLI application and an interactive Streamlit web interface.

**Tech Stack:** Python 3 | OOP | SQLite | Pandas | Streamlit | Matplotlib | CSV | JSON | Unittest

All included datasets are synthetic.

---

## Key Features

- **Product Management:** Add, search, update and manage product records.
- **Sales Management:** Record sales and automatically update available inventory.
- **CSV & JSON Import:** Load product and sales datasets in multiple formats.
- **Data Validation:** Validate product IDs, quantities, prices, dates and other fields.
- **Error Handling:** Skip invalid records while retaining valid records and logging errors.
- **Sales Analytics:** Calculate total sales, revenue and product-wise performance.
- **Top-Selling Products:** Identify best-selling products based on sales data.
- **Monthly Revenue Analysis:** Analyze monthly revenue, including months with zero sales.
- **Inventory Monitoring:** Identify products below their reorder levels.
- **Data Visualization:** Generate monthly sales and top-product charts.
- **Report Generation:** Produce Markdown sales and inventory reports.
- **Logging:** Maintain processing and validation logs.
- **Dual Interface:** Use the application through CLI or Streamlit.
- **Automated Testing:** 45 unit tests covering core functionality and edge cases.

---

## Application Screenshots

### 1. Streamlit Web Application

**Dashboard**

![Retail Dashboard](screenshots/ui_01_dashboard.png)

**Product Management**

![Product Management](screenshots/ui_02_products.png)


**Data Import and Validation Errors**

![Import Errors](screenshots/ui_05_import_errors.png)


### 2. Analytics and Visualizations

**Monthly Sales Analysis**

![Monthly Sales](charts/monthly_sales.png)



### 3. Command-Line Application

**Sales and Inventory Analysis**

![CLI Analysis](screenshots/cli_1_analysis.png)


### 4. Logging and Testing

**45 Unit Tests Passing**

![Test Results](screenshots/tests_passing.png)

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3 | Application development |
| Object-Oriented Programming | Product and Sale models |
| SQLite | Persistent database storage |
| Pandas | Data processing and business analytics |
| Streamlit | Interactive web application |
| Matplotlib | Charts and visualization |
| CSV | Structured data import and export |
| JSON | Alternative data import format |
| Unittest | Automated testing |
| Python Logging | Error and event tracking |

---

## Project Structure

```text
retail_analytics/
│
├── .streamlit/
│   └── config.toml
│
├── charts/
│   ├── monthly_sales.png
│   └── top_products.png
│
├── data/
│   ├── products.csv
│   ├── products.json
│   ├── products_messy.csv
│   ├── sales.csv
│   ├── sales.json
│   └── sales_messy.csv
│
├── logs/
│   └── retail.log
│
├── reports/
│   ├── low_stock.csv
│   └── sales_inventory_report.md
│
├── screenshots/
│   ├── cli_1_analysis.png
│   ├── cli_2_error_handling.png
│   ├── log_excerpt.png
│   ├── tests_passing.png
│   ├── ui_01_dashboard.png
│   ├── ui_02_products.png
│   ├── ui_03_sales.png
│   ├── ui_04_inventory.png
│   ├── ui_05_import_errors.png
│   └── ui_06_log.png
│
├── analytics.py
├── charts.py
├── data_loader.py
├── generate_sample.py
├── logging_config.py
├── main.py
├── models.py
├── report.py
├── repository.py
├── schema.sql
├── setup_demo.py
├── streamlit_app.py
├── retail.db
├── requirements.txt
│
├── test_analytics.py
├── test_loader.py
├── test_logging.py
├── test_models.py
├── test_repository.py
└── test_results.txt
```

---

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/thanuja1906/Retail-Analytics-System.git
cd Retail-Analytics-System
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Initialize the demo database

```bash
python setup_demo.py
```

This creates the SQLite database and loads the included clean sample product and sales datasets.

This step is optional if you want to import the files manually through the application.

### 4. Run the CLI application

```bash
python main.py
```

### 5. Run the Streamlit application

```bash
streamlit run streamlit_app.py
```

---

## Sample Datasets

The project includes clean and intentionally messy datasets to demonstrate data validation and error handling.

| Dataset | Format | Purpose |
|---|---|---|
| products.csv | CSV | Clean product records |
| products.json | JSON | Clean product records |
| sales.csv | CSV | Clean sales records |
| sales.json | JSON | Clean sales records |
| products_messy.csv | CSV | Invalid product records |
| sales_messy.csv | CSV | Invalid sales records |

Valid records are stored in SQLite, while invalid records are reported and logged.

---

## Business Rules

- Low stock is defined as stock strictly below the reorder level.
- Revenue is calculated using the unit price recorded at the time of sale, falling back to the current product price when needed.
- Historical sales imports do not modify current stock.
- Sales recorded through the application reduce available stock.
- Sales are rejected when requested quantities exceed available stock.
- Products with existing sales cannot be deleted.
- Supported date formats include YYYY-MM-DD, DD-MM-YYYY and DD/MM/YYYY.
- Monthly revenue reports include months with zero sales.

---

## Database Design

The application uses SQLite for persistent storage.

Database functionality includes:

- Product record management.
- Sales transaction storage.
- Product and sale validation.
- Search and update operations.
- Stock availability checks.
- Database constraints for data integrity.

The database schema is maintained in `schema.sql`.

---

## Testing

The project contains **45 automated unit tests** implemented using Python's `unittest` framework.

Run the test suite:

```bash
python -m unittest -v
```

Testing covers:

- Product and Sale model validation.
- Invalid quantities and prices.
- Date validation.
- Duplicate product handling.
- Unknown product IDs in sales.
- CSV and JSON loading.
- Malformed and missing files.
- SQLite repository operations.
- Inventory and overselling protection.
- Monthly revenue calculations.
- Empty-data analytics.
- Logging and error handling.

---

## Generated Outputs

The project generates several useful business outputs:

| Output | Description |
|---|---|
| `charts/monthly_sales.png` | Monthly revenue visualization |
| `charts/top_products.png` | Top-selling product visualization |
| `reports/low_stock.csv` | Low-stock product export |
| `reports/sales_inventory_report.md` | Sales and inventory report |
| `logs/retail.log` | Application processing and error logs |

---

## Author

**Thanuja Apuri**

- GitHub: [@thanuja1906](https://github.com/thanuja1906)
- LinkedIn: [Thanuja Apuri](https://www.linkedin.com/in/thanuja-apuri/)

---

*Developed as part of HCL Capstone Project 2.*
'@ | Set-Content README.md -Encoding UTF8
