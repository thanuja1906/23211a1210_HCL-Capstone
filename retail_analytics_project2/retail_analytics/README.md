# Retail Sales and Inventory Analysis (HCL Capstone Project 2)

A small retail analysis tool that loads product and sales data from **CSV or JSON**, validates it, stores the valid
records in **SQLite**, and produces sales summaries, best-seller rankings, monthly revenue, low-stock alerts, charts and a
report. It comes as a **menu-driven application** and a **Streamlit interface**. All data is synthetic.

## Quick start
```
pip install -r requirements.txt
python setup_demo.py                 # creates retail.db and loads the clean sample files (optional)

python main.py                       # menu application
streamlit run streamlit_app.py       # web interface (same database and log)

python -m unittest -v                # 45 unit tests
```
Without `setup_demo.py`, start the app and load the files yourself (menu 1 and 2, or the Import Data page):
`data/products.csv`, `data/products.json`, `data/sales.csv`, `data/sales.json`.
To see error handling, load the two *messy* files: `data/products_messy.csv`, `data/sales_messy.csv`.

## Brief requirements -> where
| Requirement | Implementation |
|---|---|
| Product and Sale classes | `models.py` (validation happens in the constructors) |
| Load CSV / JSON | `data_loader.py` (CSV, JSON list, or JSON object holding one list) |
| Validate IDs, quantities, prices, dates; handle malformed records | `models.py` validators; bad rows are skipped, reported and logged, good rows are kept |
| Store valid records in SQLite; search / update | `repository.py`, `schema.sql` |
| Total sales, revenue by product, monthly revenue, top sellers | `analytics.py` (Pandas) |
| Low stock below a user-defined reorder level | `analytics.low_stock` - menu 11, Inventory page |
| Charts: monthly sales, top products | `charts.py` (Matplotlib) |
| Log processing errors | `logging_config.py` -> `logs/retail.log` |
| Optional: discount calculation | `discount_pct` on every sale; revenue = qty x price x (1 - discount) |
| Optional: supplier details | `supplier` column, searchable |
| Optional: CSV export of low-stock products | menu 13 -> `reports/low_stock.csv`, download button in the web UI |

## Business rules (assumptions you can change)
- **Low stock** means `stock < reorder level` (strictly below). Leave the level blank to use each product's own level,
  or type one level to apply to all products.
- Revenue uses the **unit price recorded on the sale** (so later price changes do not rewrite history),
  falling back to the product's current price when the file has no price.
- **Historical sales imported from files do not change stock** (the product file already holds current stock).
  A sale recorded in the app **does** reduce stock and is refused if there is not enough.
- A product that already has sales cannot be deleted.
- Dates may be `YYYY-MM-DD`, `DD-MM-YYYY` or `DD/MM/YYYY`; they are stored as `YYYY-MM-DD`.
- Monthly revenue lists **every month in the range**, so a month with no sales appears with 0.

## Test cases from the brief
| Case | Behaviour | Test |
|---|---|---|
| Unknown product ID | sale skipped, logged | `test_repository.test_unknown_product_id_in_sale`, `test_loader.test_sales_problem_rows` |
| Negative quantity | rejected ("Quantity must be at least 1") | `test_models.test_negative_and_zero_quantity_rejected` |
| Invalid date | rejected (`2026-13-45`, `tomorrow`, `2026-02-30`, blank) | `test_models.test_invalid_dates_rejected` |
| Duplicate product | second one skipped, original untouched | `test_repository.test_duplicate_product_rejected`, `test_loader.test_good_and_bad_product_rows` |
| Missing price | rejected ("Price is missing") | `test_models.test_missing_price_rejected` |
| No sales for a month | shown as 0 in tables and marked "no sales" in the chart | `test_analytics.test_monthly_revenue_fills_month_with_no_sales` |

Also covered: invalid JSON, empty / header-only / missing / wrong-type files, missing columns, oversell protection,
duplicate sale IDs, discount range, update validation (a failed update changes nothing), empty-data analytics,
and the log file itself.

## Files
| File | Purpose |
|---|---|
| models.py | `Product`, `Sale`, validators |
| repository.py, schema.sql | SQLite storage and the database creation script |
| data_loader.py | CSV/JSON import with row-level error reports |
| analytics.py | Pandas calculations |
| charts.py | Matplotlib charts |
| report.py | Markdown sales and inventory report |
| logging_config.py | Log setup (`logs/retail.log`) |
| main.py / streamlit_app.py | Menu application / web interface |
| setup_demo.py, generate_sample.py | Demo database / regenerate `data/` |
| data/ | Clean and messy sample files (CSV + JSON) |
| reports/, charts/, logs/ | Sample outputs from a real run |
| screenshots/ | Menu app, web UI, log and test output |
| test_*.py | 45 unit tests |

## Menu application
Options: 1 load products, 2 load sales, 3 add product, 4 search, 5 update, 6 record a sale, 7 view products,
8 sales summary, 9 top sellers, 10 monthly revenue, 11 low-stock alert, 12 save charts, 13 report + low-stock CSV.
Type `cancel` at any prompt to abort.
