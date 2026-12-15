import unittest

import pandas as pd

from analytics import (inventory_value, low_stock, monthly_revenue, revenue_by_category,
                       revenue_by_product, sales_summary, top_products, unsold_products)
from models import Product, Sale
from repository import RetailRepository
from report import build_report


def build():
    repo = RetailRepository(":memory:")
    for pid, name, cat, price, stock, reorder in [("P1", "Cable", "Electronics", 100, 3, 10),
                                                  ("P2", "Pen", "Stationery", 10, 50, 10),
                                                  ("P3", "Mouse", "Electronics", 500, 10, 10),
                                                  ("P4", "Unsold", "Home", 20, 0, 5)]:
        repo.add_product(Product(pid, name, cat, price, stock, reorder, "Sup"))
    for sid, pid, q, d, disc in [("S1", "P1", 2, "2026-01-10", 0), ("S2", "P2", 10, "2026-01-20", 10),
                                 ("S3", "P3", 1, "2026-03-05", 0), ("S4", "P1", 1, "2026-03-06", 50)]:
        repo.add_sale(Sale(sid, pid, q, d, discount_pct=disc))
    return repo


class AnalyticsTests(unittest.TestCase):
    def setUp(self):
        self.repo = build()
        self.sales, self.products = self.repo.sales_df(), self.repo.products_df()

    def test_summary_with_discount(self):
        s = sales_summary(self.sales)
        # revenue: 200 + 90 + 500 + 50 = 840 ; gross 200+100+500+100 = 900
        self.assertEqual((s["orders"], s["units"]), (4, 14))
        self.assertEqual((s["gross"], s["net"], s["discount"]), (900.0, 840.0, 60.0))
        self.assertEqual(s["avg_order"], 210.0)

    def test_revenue_by_product_and_top(self):
        r = revenue_by_product(self.sales).set_index("product_id")
        self.assertEqual(r.loc["P1", "revenue"], 250.0)
        self.assertEqual(r.loc["P1", "units"], 3)
        self.assertEqual(top_products(self.sales, 1).iloc[0]["product_id"], "P3")
        self.assertEqual(top_products(self.sales, 1, by="units").iloc[0]["product_id"], "P2")
        with self.assertRaises(ValueError):
            top_products(self.sales, 1, by="profit")

    def test_monthly_revenue_fills_month_with_no_sales(self):
        m = monthly_revenue(self.sales)
        self.assertEqual(list(m["month"]), ["2026-01", "2026-02", "2026-03"])
        self.assertEqual(list(m["revenue"]), [290.0, 0.0, 550.0])
        self.assertEqual(int(m.loc[1, "orders"]), 0)

    def test_monthly_revenue_with_explicit_range(self):
        m = monthly_revenue(self.sales, start="2025-12", end="2026-04")
        self.assertEqual(len(m), 5)
        self.assertEqual(m.iloc[0]["revenue"], 0.0)
        self.assertEqual(m.iloc[-1]["revenue"], 0.0)

    def test_category_share(self):
        c = revenue_by_category(self.sales).set_index("category")
        self.assertAlmostEqual(c["share_pct"].sum(), 100.0, places=1)
        self.assertEqual(c.loc["Electronics", "revenue"], 750.0)

    def test_low_stock_uses_product_reorder_level_strictly_below(self):
        low = low_stock(self.products)
        self.assertIn("P1", set(low["product_id"]))        # 3 < 10
        self.assertIn("P4", set(low["product_id"]))        # 0 < 5
        self.assertNotIn("P3", set(low["product_id"]))     # 10 is not below 10

    def test_low_stock_user_defined_threshold(self):
        self.assertEqual(set(low_stock(self.products, 11)["product_id"]), {"P1", "P3", "P4"})
        self.assertEqual(set(low_stock(self.products, 1)["product_id"]), {"P4"})
        self.assertTrue(low_stock(self.products, 0).empty)
        self.assertEqual(low_stock(self.products, 11).iloc[0]["product_id"], "P4")     # biggest shortfall first

    def test_inventory_and_unsold(self):
        self.assertEqual(inventory_value(self.products), 3 * 100 + 50 * 10 + 10 * 500)
        self.assertEqual(list(unsold_products(self.products, self.sales)["product_id"]), ["P4"])

    def test_empty_sales_are_handled(self):
        empty = RetailRepository(":memory:").sales_df()
        self.assertEqual(sales_summary(empty)["net"], 0.0)
        self.assertTrue(revenue_by_product(empty).empty)
        self.assertTrue(top_products(empty).empty)
        self.assertTrue(monthly_revenue(empty).empty)
        self.assertTrue(revenue_by_category(empty).empty)
        self.assertTrue(low_stock(RetailRepository(":memory:").products_df()).empty)

    def test_report_contains_key_sections(self):
        text = build_report(self.products, self.sales)
        for part in ("Sales summary", "Top 5 products", "Monthly revenue", "Low-stock alert", "840.00", "2026-02"):
            self.assertIn(part, text)
        self.assertIn("No sales recorded", build_report(self.products, RetailRepository(":memory:").sales_df()))


if __name__ == "__main__":
    unittest.main()
