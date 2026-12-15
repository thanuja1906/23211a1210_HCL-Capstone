"""Core logic: Transaction model, SQLite storage, CSV I/O, reports, charts."""
import csv
import logging
import sqlite3
from dataclasses import dataclass
from datetime import datetime

import pandas as pd

logging.basicConfig(filename="tracker.log", level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")

CATEGORIES = ["Food", "Transport", "Rent", "Utilities", "Shopping", "Health",
              "Entertainment", "Education", "Salary", "Other"]
TYPES = ("income", "expense")
COLUMNS = ["id", "date", "type", "category", "amount", "description"]


class ValidationError(ValueError):
    pass


@dataclass
class Transaction:
    date: str
    type: str
    category: str
    amount: float
    description: str = ""
    id: int = None

    def __post_init__(self):
        try:
            self.date = datetime.strptime(str(self.date).strip(), "%Y-%m-%d").strftime("%Y-%m-%d")
        except ValueError:
            raise ValidationError(f"Invalid date '{self.date}' (use YYYY-MM-DD)")
        self.type = str(self.type).strip().lower()
        if self.type not in TYPES:
            raise ValidationError(f"Type must be one of {TYPES}")
        self.category = str(self.category).strip().title()
        if self.category not in CATEGORIES:
            raise ValidationError(f"Unknown category '{self.category}'. Choose from {CATEGORIES}")
        try:
            self.amount = round(float(self.amount), 2)
        except (TypeError, ValueError):
            raise ValidationError(f"Amount '{self.amount}' is not a number")
        if self.amount <= 0:
            raise ValidationError("Amount must be positive")
        self.description = str(self.description or "").strip()


class Database:
    def __init__(self, path="expenses.db"):
        self.conn = sqlite3.connect(path)
        self.conn.execute("""CREATE TABLE IF NOT EXISTS transactions(
            id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT NOT NULL, type TEXT NOT NULL,
            category TEXT NOT NULL, amount REAL NOT NULL, description TEXT)""")
        self.conn.commit()

    def add(self, t: Transaction) -> int:
        cur = self.conn.execute(
            "INSERT INTO transactions(date,type,category,amount,description) VALUES(?,?,?,?,?)",
            (t.date, t.type, t.category, t.amount, t.description))
        self.conn.commit()
        logging.info("Added transaction %s", cur.lastrowid)
        return cur.lastrowid

    def exists(self, tid: int) -> bool:
        return self.conn.execute("SELECT 1 FROM transactions WHERE id=?", (tid,)).fetchone() is not None

    def update(self, tid: int, t: Transaction):
        if not self.exists(tid):
            raise KeyError(f"No transaction with id {tid}")
        self.conn.execute("UPDATE transactions SET date=?,type=?,category=?,amount=?,description=? WHERE id=?",
                          (t.date, t.type, t.category, t.amount, t.description, tid))
        self.conn.commit()
        logging.info("Updated transaction %s", tid)

    def delete(self, tid: int):
        if not self.exists(tid):
            raise KeyError(f"No transaction with id {tid}")
        self.conn.execute("DELETE FROM transactions WHERE id=?", (tid,))
        self.conn.commit()
        logging.info("Deleted transaction %s", tid)

    def get(self, tid: int) -> Transaction:
        r = self.conn.execute("SELECT * FROM transactions WHERE id=?", (tid,)).fetchone()
        if r is None:
            raise KeyError(f"No transaction with id {tid}")
        return Transaction(*r[1:], id=r[0])

    def dataframe(self) -> pd.DataFrame:
        return pd.read_sql_query("SELECT * FROM transactions ORDER BY date, id", self.conn)

    # ---- CSV ----
    def export_csv(self, path):
        self.dataframe().to_csv(path, index=False)

    def import_csv(self, path):
        """Import valid rows; return (imported, [(line, error), ...])."""
        ok, errors = 0, []
        with open(path, newline="", encoding="utf-8") as f:
            for n, row in enumerate(csv.DictReader(f), start=2):
                try:
                    self.add(Transaction(row.get("date"), row.get("type"), row.get("category"),
                                         row.get("amount"), row.get("description", "")))
                    ok += 1
                except ValidationError as e:
                    errors.append((n, str(e)))
                    logging.warning("CSV line %d skipped: %s", n, e)
        return ok, errors


# ---------------- Calculations (pure functions, unit-tested) ----------------
def month_filter(df: pd.DataFrame, month: str) -> pd.DataFrame:
    """Rows whose date falls in month 'YYYY-MM'."""
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        raise ValidationError("Month must be YYYY-MM")
    return df[df["date"].str.startswith(month)]


def monthly_summary(df: pd.DataFrame, month: str) -> dict:
    m = month_filter(df, month)
    inc = float(m.loc[m["type"] == "income", "amount"].sum())
    exp = float(m.loc[m["type"] == "expense", "amount"].sum())
    return {"month": month, "income": round(inc, 2), "expenses": round(exp, 2),
            "balance": round(inc - exp, 2), "count": len(m)}


def category_spending(df: pd.DataFrame, month: str) -> pd.Series:
    m = month_filter(df, month)
    return m[m["type"] == "expense"].groupby("category")["amount"].sum().sort_values(ascending=False)


def monthly_trend(df: pd.DataFrame) -> pd.Series:
    e = df[df["type"] == "expense"]
    return e.groupby(e["date"].str[:7])["amount"].sum().sort_index()


def budget_status(df: pd.DataFrame, month: str, limit: float):
    """Return (spent, warning_message_or_None)."""
    spent = monthly_summary(df, month)["expenses"]
    if spent > limit:
        return spent, f"WARNING: spent {spent:.2f} exceeds budget {limit:.2f} by {spent - limit:.2f}"
    if spent >= 0.9 * limit:
        return spent, f"Heads up: {spent / limit:.0%} of budget {limit:.2f} used"
    return spent, None


def report_text(df: pd.DataFrame, month: str) -> str:
    s = monthly_summary(df, month)
    lines = [f"===== Monthly Report: {month} =====",
             f"Income   : {s['income']:>10.2f}", f"Expenses : {s['expenses']:>10.2f}",
             f"Balance  : {s['balance']:>10.2f}", f"Entries  : {s['count']}", "", "Spending by category:"]
    cats = category_spending(df, month)
    if cats.empty:
        lines.append("  (no expenses this month)")
    for c, a in cats.items():
        lines.append(f"  {c:<14}{a:>10.2f}  ({a / s['expenses']:.0%})")
    return "\n".join(lines)


# ---------------- Charts ----------------
def plot_charts(df: pd.DataFrame, month: str, save_path=None, show=True):
    import matplotlib
    if not show:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 5))
    cats = category_spending(df, month)
    if cats.empty:
        a1.text(0.5, 0.5, "No expenses", ha="center"); a1.axis("off")
    else:
        a1.pie(cats, labels=cats.index, autopct="%1.0f%%", startangle=90)
    a1.set_title(f"Spending by category ({month})")
    tr = monthly_trend(df)
    a2.plot(tr.index, tr.values, marker="o")
    a2.set_title("Monthly spending trend"); a2.set_ylabel("Expenses"); a2.grid(alpha=.3)
    plt.setp(a2.get_xticklabels(), rotation=45)
    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, dpi=120)
    if show:
        plt.show()
    plt.close(fig)
