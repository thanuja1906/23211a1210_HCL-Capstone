import os
import tempfile
import unittest

import pandas as pd

from tracker import (Database, Transaction, ValidationError, budget_status, category_spending,
                     monthly_summary, monthly_trend)


def T(d="2026-11-05", ty="expense", c="Food", a=100, desc=""):
    return Transaction(d, ty, c, a, desc)


class TestValidation(unittest.TestCase):
    def test_zero_amount(self):
        with self.assertRaises(ValidationError): T(a=0)

    def test_negative_amount(self):
        with self.assertRaises(ValidationError): T(a=-5)

    def test_non_numeric_amount(self):
        with self.assertRaises(ValidationError): T(a="abc")

    def test_invalid_date(self):
        with self.assertRaises(ValidationError): T(d="2026-13-40")

    def test_bad_type(self):
        with self.assertRaises(ValidationError): T(ty="gift")

    def test_unknown_category(self):
        with self.assertRaises(ValidationError): T(c="Spaceships")

    def test_normalisation(self):
        t = T(c=" food ", ty="EXPENSE")
        self.assertEqual((t.category, t.type), ("Food", "expense"))


class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.path = tempfile.mktemp(suffix=".db")
        self.db = Database(self.path)

    def tearDown(self):
        self.db.conn.close(); os.remove(self.path)

    def test_add_and_get(self):
        tid = self.db.add(T(a=50))
        self.assertEqual(self.db.get(tid).amount, 50)

    def test_edit(self):
        tid = self.db.add(T(a=50)); self.db.update(tid, T(a=75))
        self.assertEqual(self.db.get(tid).amount, 75)

    def test_edit_missing(self):
        with self.assertRaises(KeyError): self.db.update(999, T())

    def test_delete(self):
        tid = self.db.add(T()); self.db.delete(tid)
        self.assertTrue(self.db.dataframe().empty)

    def test_delete_missing(self):
        with self.assertRaises(KeyError): self.db.delete(999)

    def test_csv_roundtrip_and_bad_rows(self):
        p = tempfile.mktemp(suffix=".csv")
        with open(p, "w") as f:
            f.write("date,type,category,amount,description\n"
                    "2026-11-01,expense,Food,10,ok\n"
                    "bad-date,expense,Food,10,x\n"
                    "2026-11-02,expense,Food,-4,x\n")
        ok, errs = self.db.import_csv(p); os.remove(p)
        self.assertEqual((ok, len(errs)), (1, 2))


class TestCalculations(unittest.TestCase):
    def setUp(self):
        self.df = pd.DataFrame([
            (1, "2026-10-03", "expense", "Food", 200.0, ""),
            (2, "2026-11-01", "income", "Salary", 1000.0, ""),
            (3, "2026-11-04", "expense", "Food", 150.0, ""),
            (4, "2026-11-09", "expense", "Rent", 400.0, ""),
        ], columns=["id", "date", "type", "category", "amount", "description"])

    def test_summary(self):
        s = monthly_summary(self.df, "2026-11")
        self.assertEqual((s["income"], s["expenses"], s["balance"]), (1000.0, 550.0, 450.0))

    def test_empty_month(self):
        s = monthly_summary(self.df, "2025-01")
        self.assertEqual((s["income"], s["expenses"], s["count"]), (0, 0, 0))
        self.assertTrue(category_spending(self.df, "2025-01").empty)

    def test_bad_month(self):
        with self.assertRaises(ValidationError): monthly_summary(self.df, "Nov")

    def test_category(self):
        c = category_spending(self.df, "2026-11")
        self.assertEqual(list(c.index), ["Rent", "Food"]); self.assertEqual(c["Food"], 150.0)

    def test_trend(self):
        self.assertEqual(monthly_trend(self.df).to_dict(), {"2026-10": 200.0, "2026-11": 550.0})

    def test_budget(self):
        self.assertIn("exceeds", budget_status(self.df, "2026-11", 500)[1])
        self.assertIn("Heads up", budget_status(self.df, "2026-11", 600)[1])
        self.assertIsNone(budget_status(self.df, "2026-11", 2000)[1])


if __name__ == "__main__":
    unittest.main(verbosity=2)
