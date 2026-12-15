"""Product and Sale classes with strict validation."""
import math
import re
from datetime import datetime

DATE_FORMATS = ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y")
_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9\-_]*$")


class ValidationError(ValueError):
    """Raised when a product or sale record is invalid."""


def _blank(value):
    return value is None or (isinstance(value, str) and value.strip() == "") or \
        (isinstance(value, float) and math.isnan(value))


def clean_id(value, label):
    if _blank(value):
        raise ValidationError(f"{label} is missing.")
    text = str(value).strip().upper()
    if len(text) > 30 or not _ID_RE.match(text):
        raise ValidationError(f"{label} '{text}' is invalid (letters, digits, - and _ only, max 30).")
    return text


def clean_text(value, label, required=True, max_len=80):
    if _blank(value):
        if required:
            raise ValidationError(f"{label} is missing.")
        return ""
    text = " ".join(str(value).split())
    if len(text) > max_len:
        raise ValidationError(f"{label} is too long (max {max_len} characters).")
    return text


def parse_price(value, label="Price"):
    if _blank(value) or isinstance(value, bool):
        raise ValidationError(f"{label} is missing.")
    try:
        number = float(str(value).replace(",", "").strip())
    except ValueError:
        raise ValidationError(f"{label} '{value}' is not a number.") from None
    if math.isnan(number) or math.isinf(number) or number <= 0:
        raise ValidationError(f"{label} must be greater than 0 (got {value}).")
    return round(number, 2)


def parse_int(value, label, minimum):
    if _blank(value) or isinstance(value, bool):
        raise ValidationError(f"{label} is missing.")
    try:
        number = float(str(value).strip())
    except ValueError:
        raise ValidationError(f"{label} '{value}' is not a number.") from None
    if math.isnan(number) or math.isinf(number) or not number.is_integer():
        raise ValidationError(f"{label} must be a whole number (got {value}).")
    number = int(number)
    if number < minimum:
        raise ValidationError(f"{label} must be at least {minimum} (got {number}).")
    return number


def parse_date(value):
    """Accept YYYY-MM-DD, DD-MM-YYYY or DD/MM/YYYY; return ISO text."""
    if _blank(value):
        raise ValidationError("Date is missing.")
    text = str(value).strip()
    for fmt in DATE_FORMATS:
        try:
            parsed = datetime.strptime(text, fmt)
        except ValueError:
            continue
        if not 2000 <= parsed.year <= 2100:
            raise ValidationError(f"Date '{text}' is outside the supported range (2000-2100).")
        return parsed.strftime("%Y-%m-%d")
    raise ValidationError(f"Invalid date '{text}' (use YYYY-MM-DD).")


def parse_discount(value):
    if _blank(value):
        return 0.0
    try:
        number = float(str(value).strip().rstrip("%"))
    except ValueError:
        raise ValidationError(f"Discount '{value}' is not a number.") from None
    if math.isnan(number) or not 0 <= number <= 100:
        raise ValidationError(f"Discount must be between 0 and 100 (got {value}).")
    return round(number, 2)


class Product:
    def __init__(self, product_id, name, category, price, stock, reorder_level=10, supplier=""):
        self.product_id = clean_id(product_id, "Product ID")
        self.name = clean_text(name, "Product name")
        self.category = clean_text(category, "Category", max_len=40)
        self.price = parse_price(price)
        self.stock = parse_int(stock, "Stock", 0)
        self.reorder_level = parse_int(10 if _blank(reorder_level) else reorder_level, "Reorder level", 0)
        self.supplier = clean_text(supplier, "Supplier", required=False, max_len=60)

    def to_dict(self):
        return {"product_id": self.product_id, "name": self.name, "category": self.category,
                "price": self.price, "stock": self.stock, "reorder_level": self.reorder_level,
                "supplier": self.supplier}

    def __repr__(self):
        return f"Product({self.product_id!r}, {self.name!r}, price={self.price}, stock={self.stock})"


class Sale:
    def __init__(self, sale_id, product_id, quantity, sale_date, unit_price=None, discount_pct=0):
        self.sale_id = clean_id(sale_id, "Sale ID")
        self.product_id = clean_id(product_id, "Product ID")
        self.quantity = parse_int(quantity, "Quantity", 1)
        self.sale_date = parse_date(sale_date)
        self.unit_price = None if _blank(unit_price) else parse_price(unit_price, "Unit price")
        self.discount_pct = parse_discount(discount_pct)

    @property
    def revenue(self):
        if self.unit_price is None:
            raise ValueError("unit_price not set yet")
        return round(self.quantity * self.unit_price * (1 - self.discount_pct / 100), 2)
