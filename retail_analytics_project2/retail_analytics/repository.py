"""SQLite storage for products and sales."""
import logging
import re
import sqlite3

import pandas as pd

from models import Product, Sale, ValidationError, clean_id

logging.getLogger("retail").addHandler(logging.NullHandler())   # silent unless setup_logging() is called
log = logging.getLogger("retail.db")

PRODUCT_COLS = ["product_id", "name", "category", "price", "stock", "reorder_level", "supplier"]


class DuplicateProduct(Exception): pass
class DuplicateSale(Exception): pass
class UnknownProduct(Exception): pass
class ProductNotFound(Exception): pass
class ProductInUse(Exception): pass
class InsufficientStock(Exception): pass


SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    product_id TEXT PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL,
    price REAL NOT NULL CHECK (price > 0), stock INTEGER NOT NULL CHECK (stock >= 0),
    reorder_level INTEGER NOT NULL DEFAULT 10 CHECK (reorder_level >= 0), supplier TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS sales (
    sale_id TEXT PRIMARY KEY, product_id TEXT NOT NULL REFERENCES products(product_id),
    quantity INTEGER NOT NULL CHECK (quantity > 0), unit_price REAL NOT NULL CHECK (unit_price > 0),
    discount_pct REAL NOT NULL DEFAULT 0 CHECK (discount_pct BETWEEN 0 AND 100), sale_date TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS idx_sales_date ON sales(sale_date);
CREATE INDEX IF NOT EXISTS idx_sales_product ON sales(product_id);
"""


class RetailRepository:
    def __init__(self, db_path="retail.db"):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.execute("PRAGMA foreign_keys = ON")
        with self.conn:
            self.conn.executescript(SCHEMA)

    # ------------------------------------------------------------- products
    def add_product(self, p: Product, quiet=False):
        try:
            with self.conn:
                self.conn.execute("INSERT INTO products VALUES (?,?,?,?,?,?,?)",
                                  (p.product_id, p.name, p.category, p.price, p.stock, p.reorder_level, p.supplier))
        except sqlite3.IntegrityError:
            raise DuplicateProduct(f"Product {p.product_id} already exists.") from None
        if not quiet:
            log.info("Product added: %s", p.product_id)

    def get_product(self, product_id):
        pid = clean_id(product_id, "Product ID")
        row = self.conn.execute("SELECT " + ",".join(PRODUCT_COLS) + " FROM products WHERE product_id = ?", (pid,)).fetchone()
        if row is None:
            raise ProductNotFound(f"No product with ID {pid}.")
        return Product(*row)

    def product_exists(self, product_id):
        try:
            pid = clean_id(product_id, "Product ID")
        except ValidationError:
            return False
        return self.conn.execute("SELECT 1 FROM products WHERE product_id = ?", (pid,)).fetchone() is not None

    def search_products(self, term):
        term = (term or "").strip().lower()
        if not term:
            return []
        like = f"%{term}%"
        rows = self.conn.execute(
            "SELECT " + ",".join(PRODUCT_COLS) + " FROM products WHERE lower(product_id) LIKE ? OR lower(name) LIKE ? "
            "OR lower(category) LIKE ? OR lower(supplier) LIKE ? ORDER BY product_id", (like,) * 4).fetchall()
        return [Product(*r) for r in rows]

    def update_product(self, product_id, **changes):
        """Update any of name, category, price, stock, reorder_level, supplier. Re-validates the whole record."""
        allowed = {"name", "category", "price", "stock", "reorder_level", "supplier"}
        bad = set(changes) - allowed
        if bad:
            raise ValueError("Cannot update: " + ", ".join(sorted(bad)))
        current = self.get_product(product_id).to_dict()
        current.update({k: v for k, v in changes.items() if v is not None})
        p = Product(**current)
        with self.conn:
            self.conn.execute("UPDATE products SET name=?, category=?, price=?, stock=?, reorder_level=?, supplier=? "
                              "WHERE product_id=?", (p.name, p.category, p.price, p.stock, p.reorder_level, p.supplier, p.product_id))
        log.info("Product updated: %s %s", p.product_id, sorted(k for k, v in changes.items() if v is not None))
        return p

    def delete_product(self, product_id):
        pid = self.get_product(product_id).product_id
        if self.conn.execute("SELECT 1 FROM sales WHERE product_id = ? LIMIT 1", (pid,)).fetchone():
            raise ProductInUse(f"Product {pid} has sales records and cannot be deleted.")
        with self.conn:
            self.conn.execute("DELETE FROM products WHERE product_id = ?", (pid,))
        log.info("Product deleted: %s", pid)

    def products_df(self):
        rows = self.conn.execute("SELECT " + ",".join(PRODUCT_COLS) + " FROM products ORDER BY product_id").fetchall()
        return pd.DataFrame(rows, columns=PRODUCT_COLS)

    # ---------------------------------------------------------------- sales
    def add_sale(self, s: Sale, reduce_stock=False):
        """Store a sale. Historical imports use reduce_stock=False (stock file is already current);
        a live sale uses reduce_stock=True and fails if there is not enough stock."""
        if not self.product_exists(s.product_id):
            raise UnknownProduct(f"Unknown product ID {s.product_id}.")
        product = self.get_product(s.product_id)
        if reduce_stock and product.stock < s.quantity:
            raise InsufficientStock(f"Only {product.stock} unit(s) of {product.product_id} in stock (requested {s.quantity}).")
        price = s.unit_price if s.unit_price is not None else product.price
        try:
            with self.conn:
                self.conn.execute("INSERT INTO sales VALUES (?,?,?,?,?,?)",
                                  (s.sale_id, s.product_id, s.quantity, price, s.discount_pct, s.sale_date))
                if reduce_stock:
                    self.conn.execute("UPDATE products SET stock = stock - ? WHERE product_id = ?", (s.quantity, s.product_id))
        except sqlite3.IntegrityError:
            raise DuplicateSale(f"Sale {s.sale_id} already exists.") from None
        if reduce_stock:      # live sale; bulk imports are summarised by the loader instead
            log.info("Sale recorded: %s x%s of %s", s.sale_id, s.quantity, s.product_id)

    def next_sale_id(self):
        highest = 0
        for (sid,) in self.conn.execute("SELECT sale_id FROM sales"):
            m = re.fullmatch(r"S(\d+)", sid)
            if m:
                highest = max(highest, int(m.group(1)))
        return f"S{highest + 1:05d}"

    def sales_df(self):
        rows = self.conn.execute(
            "SELECT s.sale_id, s.product_id, p.name, p.category, s.quantity, s.unit_price, s.discount_pct, s.sale_date "
            "FROM sales s JOIN products p ON p.product_id = s.product_id ORDER BY s.sale_date, s.sale_id").fetchall()
        df = pd.DataFrame(rows, columns=["sale_id", "product_id", "product_name", "category", "quantity",
                                         "unit_price", "discount_pct", "sale_date"])
        df["sale_date"] = pd.to_datetime(df["sale_date"])
        df["gross"] = (df["quantity"] * df["unit_price"]).round(2)
        df["revenue"] = (df["gross"] * (1 - df["discount_pct"] / 100)).round(2)
        return df

    def counts(self):
        return (self.conn.execute("SELECT COUNT(*) FROM products").fetchone()[0],
                self.conn.execute("SELECT COUNT(*) FROM sales").fetchone()[0])

    def close(self):
        self.conn.close()
