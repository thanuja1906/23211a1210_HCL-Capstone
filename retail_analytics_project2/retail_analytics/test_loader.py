import logging
import os
import tempfile
import unittest

from data_loader import load_products, load_sales
from repository import RetailRepository

PHEAD = "product_id,name,category,price,stock,reorder_level,supplier\n"
SHEAD = "sale_id,product_id,quantity,sale_date,unit_price,discount_pct\n"


class LoaderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = RetailRepository(":memory:")

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, text):
        path = os.path.join(self.tmp.name, name)
        with open(path, "w", newline="") as f:
            f.write(text)
        return path

    def test_good_and_bad_product_rows(self):
        text = (PHEAD + "P1,Mug,Home,100,10,5,\n"
                        "P1,Mug again,Home,100,10,5,\n"        # duplicate product
                        "P2,Case,Home,,10,5,\n"                # missing price
                        "P3,Bottle,Home,-9,10,5,\n"            # negative price
                        "P4,,Home,9,10,5,\n"                   # blank name
                        "P5,Lamp,Home,50,3,5,\n")              # valid
        rep = load_products(self.write("p.csv", text), self.repo)
        self.assertEqual((rep.added, rep.skipped), (2, 4))
        self.assertTrue(any("already exists" in e for e in rep.errors))
        self.assertTrue(any("Price is missing" in e for e in rep.errors))
        self.assertEqual(self.repo.counts()[0], 2)

    def test_sales_problem_rows(self):
        load_products(self.write("p.csv", PHEAD + "P1,Mug,Home,100,10,5,\n"), self.repo)
        text = (SHEAD + "S1,P1,2,2026-01-05,,0\n"            # valid
                        "S2,P9,1,2026-01-05,,0\n"            # unknown product
                        "S3,P1,-4,2026-01-05,,0\n"           # negative qty
                        "S4,P1,1,2026-99-99,,0\n"            # invalid date
                        "S1,P1,1,2026-01-06,,0\n"            # duplicate sale id
                        "S5,P1,1,2026-01-07,,10\n")          # valid with discount
        rep = load_sales(self.write("s.csv", text), self.repo)
        self.assertEqual((rep.added, rep.skipped), (2, 4))
        joined = " ".join(rep.errors)
        for fragment in ("Unknown product ID P9", "at least 1", "Invalid date", "already exists"):
            self.assertIn(fragment, joined)
        self.assertEqual(self.repo.counts()[1], 2)

    def test_errors_are_written_to_log(self):
        with self.assertLogs("retail.loader", level="WARNING") as cm:
            load_products(self.write("p.csv", PHEAD + "P1,Mug,Home,,10,5,\n"), self.repo)
        self.assertIn("Price is missing", cm.output[0])

    def test_empty_file(self):
        for text in ("", "  \n "):
            rep = load_products(self.write("e.csv", text), self.repo)
            self.assertFalse(rep.ok)
            self.assertIn("empty", rep.fatal.lower())

    def test_header_only_file(self):
        rep = load_sales(self.write("h.csv", SHEAD), self.repo)
        self.assertIn("no data rows", rep.fatal)

    def test_missing_file_and_bad_extension(self):
        self.assertIn("not found", load_products(os.path.join(self.tmp.name, "x.csv"), self.repo).fatal.lower())
        self.assertIn("Unsupported", load_products(self.write("a.txt", "hello"), self.repo).fatal)

    def test_missing_columns(self):
        rep = load_products(self.write("c.csv", "product_id,name\nP1,Mug\n"), self.repo)
        self.assertIn("Missing column", rep.fatal)

    def test_invalid_json(self):
        rep = load_products(self.write("bad.json", '{"products": [ {"product_id": "P1", '), self.repo)
        self.assertIn("Invalid JSON", rep.fatal)

    def test_json_formats(self):
        rec = '{"product_id": "P1", "name": "Mug", "category": "Home", "price": 10, "stock": 3}'
        self.assertEqual(load_products(self.write("a.json", f'[{rec}]'), self.repo).added, 1)
        rec2 = rec.replace("P1", "P2")
        self.assertEqual(load_products(self.write("b.json", '{"products": [%s]}' % rec2), self.repo).added, 1)
        rep = load_products(self.write("c.json", '[1, "x"]'), self.repo)
        self.assertEqual((rep.added, rep.skipped), (0, 2))

    def test_json_sales_with_date_alias_and_ddmmyyyy(self):
        load_products(self.write("p.csv", PHEAD + "P1,Mug,Home,100,10,5,\n"), self.repo)
        text = '{"sales": [{"sale_id": "J1", "product_id": "p1", "quantity": 2, "date": "12/09/2026"}]}'
        self.assertEqual(load_sales(self.write("s.json", text), self.repo).added, 1)
        self.assertEqual(self.repo.sales_df().iloc[0]["sale_date"].strftime("%Y-%m-%d"), "2026-09-12")


if __name__ == "__main__":
    unittest.main()
