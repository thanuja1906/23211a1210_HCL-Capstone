# Expense Tracker(HCL Capstone 4)
### Personal Expense Management and Analysis System

A Python-based expense tracking application designed to record, manage, categorize and analyze personal expenses. The application supports transaction management, persistent SQLite storage, CSV-based sample data, expense reporting and automated testing.

**Tech Stack:** Python 3 | SQLite | CSV | Matplotlib | Unittest

---

## Key Features

- **Expense Management:** Add, view and manage expense transactions.
- **Transaction Tracking:** Maintain expense records with transaction details.
- **SQLite Database:** Store expense records persistently.
- **Expense Categorization:** Organize transactions by category.
- **Expense Analysis:** Analyze spending patterns and expense summaries.
- **Report Generation:** Generate visual expense reports.
- **CSV Support:** Work with sample transaction datasets.
- **Automated Testing:** Validate application functionality using Python unittest.

---

## Project Report

### Expense Analysis Report

![Expense Analysis Report](report_2026-11.png)

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3 | Application development |
| SQLite | Database management |
| CSV | Transaction data handling |
| Matplotlib | Report visualization |
| Unittest | Automated testing |

---

## Project Structure

```text
expense_tracker/
│
├── app.py
├── main.py
├── tracker.py
├── expenses.db
├── requirements.txt
├── README.md
├── sample_transactions.csv
├── report_2026-11.png
└── test_tracker.py
```

---

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/thanuja1906/Expense-Tracker.git
cd Expense-Tracker
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the application

Main application:

```bash
python main.py
```

Alternative application interface:

```bash
python app.py
```

### 4. Run unit tests

```bash
python -m unittest -v
```

---

## Sample Dataset

The project includes `sample_transactions.csv` for working with sample expense records.

The SQLite database `expenses.db` provides persistent storage for transaction information.

---

## Testing

Automated tests are implemented in `test_tracker.py`.

Run the tests using:

```bash
python -m unittest -v
```

---

## Future Enhancements

- Monthly and yearly expense comparisons.
- Budget management and spending limits.
- Interactive expense dashboards.
- Category-wise spending visualizations.
- CSV and PDF report exports.

---

## Author

**Thanuja Apuri**

- GitHub: [@thanuja1906](https://github.com/thanuja1906)
- LinkedIn: [Thanuja Apuri](https://www.linkedin.com/in/thanuja-apuri/)

---

*Developed as a Python-based Expense Tracker project.*
'@ | Set-Content README.md -Encoding UTF8
