import unittest

from models import Product, Sale
from repository import (DuplicateProduct, DuplicateSale, InsufficientStock, ProductInUse,
                        ProductNotFound, RetailRepository, UnknownProduct)


def prod(pid="P001", name="USB Cable", stock=20, price=100, cat="Electronics", reorder=10):
    return Product(pid, name, cat, price, stock, reorder, "Apex")


class RepositoryTests(unittest.TestCase):
    def setUp(self):
        self.repo = RetailRepository(":memory:")

    def test_duplicate_product_rejected(self):
        self.repo.add_product(prod())
        with self.assertRaises(DuplicateProduct):
            self.repo.add_product(prod(name="Other"))
        self.assertEqual(self.repo.counts()[0], 1)
        self.assertEqual(self.repo.get_product("p001").name, "USB Cable")     # original untouched

    def test_unknown_product_id_in_sale(self):
        with self.assertRaises(UnknownProduct):
            self.repo.add_sale(Sale("S1", "NOPE", 1, "2026-01-01"))
        self.assertEqual(self.repo.counts()[1], 0)

    def test_sale_uses_product_price_when_none_given(self):
        self.repo.add_product(prod(price=250))
        self.repo.add_sale(Sale("S1", "P001", 2, "2026-01-01", discount_pct=10))
        row = self.repo.sales_df().iloc[0]
        self.assertEqual((row["unit_price"], row["gross"], row["revenue"]), (250.0, 500.0, 450.0))

    def test_historical_load_does_not_change_stock(self):
        self.repo.add_product(prod(stock=20))
        self.repo.add_sale(Sale("S1", "P001", 5, "2026-01-01"))
        self.assertEqual(self.repo.get_product("P001").stock, 20)

    def test_live_sale_reduces_stock_and_blocks_oversell(self):
        self.repo.add_product(prod(stock=5))
        self.repo.add_sale(Sale("S1", "P001", 3, "2026-01-01"), reduce_stock=True)
        self.assertEqual(self.repo.get_product("P001").stock, 2)
        with self.assertRaises(InsufficientStock):
            self.repo.add_sale(Sale("S2", "P001", 3, "2026-01-02"), reduce_stock=True)
        self.assertEqual(self.repo.get_product("P001").stock, 2)
        self.assertEqual(self.repo.counts()[1], 1)

    def test_duplicate_sale_id_rejected_and_stock_untouched(self):
        self.repo.add_product(prod(stock=10))
        self.repo.add_sale(Sale("S1", "P001", 1, "2026-01-01"), reduce_stock=True)
        with self.assertRaises(DuplicateSale):
            self.repo.add_sale(Sale("S1", "P001", 1, "2026-01-01"), reduce_stock=True)
        self.assertEqual(self.repo.get_product("P001").stock, 9)

    def test_update_product(self):
        self.repo.add_product(prod())
        p = self.repo.update_product("p001", price=120, stock=7, supplier="New Co")
        self.assertEqual((p.price, p.stock, p.supplier), (120.0, 7, "New Co"))
        self.assertEqual(self.repo.get_product("P001").name, "USB Cable")

    def test_invalid_update_changes_nothing(self):
        from models import ValidationError
        self.repo.add_product(prod())
        with self.assertRaises(ValidationError):
            self.repo.update_product("P001", price=-5)
        self.assertEqual(self.repo.get_product("P001").price, 100.0)
        with self.assertRaises(ProductNotFound):
            self.repo.update_product("NOPE", price=5)

    def test_delete_rules(self):
        self.repo.add_product(prod("P001"))
        self.repo.add_product(prod("P002", "Mouse"))
        self.repo.add_sale(Sale("S1", "P001", 1, "2026-01-01"))
        with self.assertRaises(ProductInUse):
            self.repo.delete_product("P001")
        self.repo.delete_product("P002")
        with self.assertRaises(ProductNotFound):
            self.repo.get_product("P002")

    def test_search(self):
        self.repo.add_product(prod("P001", "USB Cable"))
        self.repo.add_product(prod("P002", "Wireless Mouse", cat="Electronics"))
        self.repo.add_product(prod("P003", "Notebook", cat="Stationery"))
        self.assertEqual([p.product_id for p in self.repo.search_products("mouse")], ["P002"])
        self.assertEqual(len(self.repo.search_products("electronics")), 2)
        self.assertEqual(self.repo.search_products("zzz"), [])
        self.assertEqual(self.repo.search_products(""), [])

    def test_next_sale_id(self):
        self.assertEqual(self.repo.next_sale_id(), "S00001")
        self.repo.add_product(prod())
        self.repo.add_sale(Sale("S00007", "P001", 1, "2026-01-01"))
        self.repo.add_sale(Sale("J0001", "P001", 1, "2026-01-01"))
        self.assertEqual(self.repo.next_sale_id(), "S00008")


if __name__ == "__main__":
    unittest.main()
