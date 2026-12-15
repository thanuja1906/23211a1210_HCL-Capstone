import unittest

from models import Product, Sale, ValidationError, parse_date, parse_int, parse_price


class ProductValidationTests(unittest.TestCase):
    def good(self, **kw):
        a = dict(product_id="p001", name="USB Cable", category="Electronics", price="199.50", stock="20")
        a.update(kw)
        return Product(**a)

    def test_valid_product_normalised(self):
        p = self.good()
        self.assertEqual((p.product_id, p.price, p.stock, p.reorder_level), ("P001", 199.5, 20, 10))

    def test_missing_price_rejected(self):
        for bad in (None, "", "   "):
            with self.subTest(price=bad), self.assertRaisesRegex(ValidationError, "Price is missing"):
                self.good(price=bad)

    def test_bad_prices_rejected(self):
        for bad in ("abc", -5, 0, "-0.01", float("nan")):
            with self.subTest(price=bad), self.assertRaises(ValidationError):
                self.good(price=bad)

    def test_invalid_product_ids_rejected(self):
        for bad in ("", None, "P 1", "P@1", "x" * 40):
            with self.subTest(pid=bad), self.assertRaises(ValidationError):
                self.good(product_id=bad)

    def test_negative_or_fractional_stock_rejected(self):
        for bad in (-1, "2.5", "abc", None):
            with self.subTest(stock=bad), self.assertRaises(ValidationError):
                self.good(stock=bad)

    def test_blank_name_rejected(self):
        with self.assertRaises(ValidationError):
            self.good(name="  ")


class SaleValidationTests(unittest.TestCase):
    def sale(self, **kw):
        a = dict(sale_id="s1", product_id="p001", quantity=2, sale_date="2026-03-05")
        a.update(kw)
        return Sale(**a)

    def test_valid_sale(self):
        s = self.sale(unit_price=100, discount_pct=10)
        self.assertEqual((s.sale_id, s.product_id, s.sale_date), ("S1", "P001", "2026-03-05"))
        self.assertEqual(s.revenue, 180.0)

    def test_negative_and_zero_quantity_rejected(self):
        for bad in (-4, 0, "-1"):
            with self.subTest(q=bad), self.assertRaises(ValidationError):
                self.sale(quantity=bad)

    def test_fractional_quantity_rejected(self):
        with self.assertRaises(ValidationError):
            self.sale(quantity="2.5")

    def test_invalid_dates_rejected(self):
        for bad in ("2026-13-45", "2026-02-30", "tomorrow", "", None, "31/31/2026", "1999-01-01"):
            with self.subTest(date=bad), self.assertRaises(ValidationError):
                parse_date(bad)

    def test_date_formats_normalised(self):
        for text in ("2026-09-12", "12-09-2026", "12/09/2026"):
            self.assertEqual(parse_date(text), "2026-09-12")

    def test_discount_range(self):
        self.assertEqual(self.sale(discount_pct="").discount_pct, 0.0)
        self.assertEqual(self.sale(discount_pct="10%").discount_pct, 10.0)
        for bad in (-1, 101, "abc"):
            with self.subTest(d=bad), self.assertRaises(ValidationError):
                self.sale(discount_pct=bad)

    def test_helpers(self):
        self.assertEqual(parse_price("1,299.5"), 1299.5)
        self.assertEqual(parse_int("5.0", "Qty", 1), 5)


if __name__ == "__main__":
    unittest.main()
