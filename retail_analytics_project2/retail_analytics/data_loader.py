"""Load product and sales data from CSV or JSON files; bad records are logged and skipped."""
import csv
import io
import json
import logging
import os

from models import Product, Sale, ValidationError
from repository import (DuplicateProduct, DuplicateSale, UnknownProduct)

log = logging.getLogger("retail.loader")


class LoadError(Exception):
    """The whole file is unusable (missing, empty, bad JSON, wrong columns)."""


class LoadReport:
    def __init__(self, source):
        self.source = source
        self.added = 0
        self.skipped = 0
        self.errors = []          # row-level problems
        self.fatal = None         # file-level problem

    @property
    def ok(self):
        return self.fatal is None

    def __str__(self):
        name = os.path.basename(self.source)
        if self.fatal:
            return f"{name}: FAILED - {self.fatal}"
        text = f"{name}: {self.added} record(s) loaded, {self.skipped} skipped."
        return text + ("\n  " + "\n  ".join(self.errors) if self.errors else "")


def _norm(key):
    return str(key).strip().lower().replace(" ", "_")


def _read_rows(path, required):
    if not os.path.isfile(path):
        raise LoadError(f"File not found: {path}")
    with open(path, encoding="utf-8-sig") as f:
        text = f.read()
    if not text.strip():
        raise LoadError("File is empty.")
    ext = os.path.splitext(path)[1].lower()
    if ext == ".csv":
        reader = csv.DictReader(io.StringIO(text))
        headers = {_norm(h) for h in (reader.fieldnames or []) if h}
        missing = [c for c in required if not any(alias in headers for alias in c.split("|"))]
        if missing:
            raise LoadError("Missing column(s): " + ", ".join(m.replace("|", " or ") for m in missing))
        rows = [{_norm(k): v for k, v in row.items() if k} for row in reader]
        return rows, 2                               # first data row is file line 2
    if ext == ".json":
        try:
            data = json.loads(text)
        except json.JSONDecodeError as e:
            raise LoadError(f"Invalid JSON ({e.msg} at line {e.lineno}, column {e.colno}).") from None
        if isinstance(data, dict):
            lists = [v for v in data.values() if isinstance(v, list)]
            if len(lists) != 1:
                raise LoadError("JSON object must contain exactly one list of records.")
            data = lists[0]
        if not isinstance(data, list):
            raise LoadError("JSON must be a list of records.")
        rows = [{_norm(k): v for k, v in r.items()} if isinstance(r, dict) else r for r in data]
        return rows, 1
    raise LoadError(f"Unsupported file type '{ext}' (use .csv or .json).")


def _load(path, repo, required, build):
    report = LoadReport(path)
    try:
        rows, first = _read_rows(path, required)
    except LoadError as e:
        report.fatal = str(e)
        log.error("%s: %s", os.path.basename(path), e)
        return report
    if not rows:
        report.fatal = "File has no data rows."
        log.error("%s: no data rows", os.path.basename(path))
        return report
    for i, row in enumerate(rows, start=first):
        try:
            if not isinstance(row, dict):
                raise ValidationError("Record is not an object/row.")
            build(repo, row)
            report.added += 1
        except (ValidationError, DuplicateProduct, DuplicateSale, UnknownProduct) as e:
            report.skipped += 1
            msg = f"Row {i}: {e}"
            report.errors.append(msg)
            log.warning("%s | %s", os.path.basename(path), msg)
    log.info("%s: loaded %d, skipped %d", os.path.basename(path), report.added, report.skipped)
    return report


def load_products(path, repo):
    def build(repo, r):
        repo.add_product(Product(r.get("product_id"), r.get("name"), r.get("category"), r.get("price"),
                                 r.get("stock"), r.get("reorder_level"), r.get("supplier")), quiet=True)
    return _load(path, repo, ["product_id", "name", "category", "price", "stock"], build)


def load_sales(path, repo):
    def build(repo, r):
        sale = Sale(r.get("sale_id"), r.get("product_id"), r.get("quantity"),
                    r.get("sale_date", r.get("date")), r.get("unit_price"), r.get("discount_pct"))
        repo.add_sale(sale, reduce_stock=False)
    return _load(path, repo, ["sale_id", "product_id", "quantity", "sale_date|date"], build)
