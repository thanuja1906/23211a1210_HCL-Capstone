# Smart Expense Tracker and Monthly Report

Menu-driven personal finance tracker: records income and expenses in SQLite, imports/exports CSV, and produces monthly category-wise summaries and charts.

**Stack:** Python 3, OOP (dataclass), SQLite, Pandas, Matplotlib, datetime, unittest, logging.

## Setup and run
```bash
pip install pandas matplotlib
python main.py                 # start the app
python -m unittest -v test_tracker   # run the tests
```
Quick demo: choose `9` (Import CSV, press Enter for `sample_transactions.csv`), then `6` (report) and `7` (charts, saved as `report_YYYY-MM.png`).

## Menu
| Option | What it does |
|---|---|
| 1 | Add a transaction (date, type, category, amount, description) |
| 2 | View all transactions |
| 3 / 4 | Edit / delete by id |
| 5 / 9 | Export / import CSV (invalid rows are skipped and reported) |
| 6 | Monthly report: income, expenses, balance, category breakdown |
| 7 | Charts: category pie + monthly spending trend |
| 8 | Set monthly budget (warning at 90% and when exceeded) |

## Files
- `tracker.py` – `Transaction` (validation), `Database` (SQLite + CSV), pure calculation functions, charts
- `main.py` – menu and error handling
- `test_tracker.py` – 19 unit tests
- `sample_transactions.csv` – sample data (last 3 rows are deliberately invalid)
- `tracker.log` – log of adds/edits/deletes and skipped CSV rows

## Validation rules
Date `YYYY-MM-DD`; type `income`/`expense`; category from a fixed list; amount a number > 0.

## Test cases covered
| Case | Result |
|---|---|
| Zero / negative / non-numeric amount | `ValidationError` |
| Invalid date | `ValidationError` |
| Unknown category | `ValidationError` |
| Empty month | zero totals, "no expenses" message, empty chart |
| Edit / delete non-existent id | `KeyError`, friendly message |
| CSV with bad rows | good rows imported, bad rows listed with line number |
| Budget exceeded / near limit | warning message |

## Sample result (November 2026, sample data)
Income 30000.00, Expenses 19450.00, Balance 10550.00; Rent 41%, Shopping 22%, Food 19%.

## Submission checklist
- [x] Python code and database (`expenses.db` is created on first run)
- [x] Sample transaction CSV
- [x] Monthly report and charts (`report_2026-11.png`)
- [x] Test cases and user instructions
- [ ] Add your own screenshots of the menu and report
