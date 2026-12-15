"""Create synthetic sample data in data/: clean files plus *_messy files that contain the brief's problem cases."""
import csv
import json
import random
from datetime import date, timedelta

random.seed(11)
catalog = {
    "Electronics": ["USB-C Cable", "Wireless Mouse", "Bluetooth Speaker", "Power Bank 10000mAh", "HDMI Cable", "Phone Stand"],
    "Grocery": ["Basmati Rice 5kg", "Olive Oil 1L", "Green Tea 100g", "Peanut Butter", "Oats 1kg", "Dark Chocolate"],
    "Stationery": ["A4 Notebook", "Gel Pen Pack", "Sticky Notes", "Highlighter Set", "Desk Organiser", "Stapler"],
    "Home": ["LED Bulb 9W", "Steel Bottle 1L", "Cotton Towel", "Storage Box", "Wall Clock", "Door Mat"],
    "Fitness": ["Yoga Mat", "Skipping Rope", "Resistance Band", "Shaker Bottle", "Hand Grip", "Gym Towel"],
}
price_range = {"Electronics": (199, 1499), "Grocery": (60, 650), "Stationery": (25, 350),
               "Home": (89, 799), "Fitness": (149, 899)}
suppliers = ["Apex Distributors", "BrightLine Traders", "Northgate Supply", "Urban Wholesale", "Zenith Imports"]

products, pid = [], 1
for cat, names in catalog.items():
    for n in names:
        lo, hi = price_range[cat]
        reorder = random.choice([10, 12, 15, 20, 25])
        stock = random.choice([random.randint(0, reorder - 1)] * 2 + [random.randint(reorder, 140)] * 8)  # ~20% low
        products.append([f"P{pid:03d}", n, cat, round(random.uniform(lo, hi) / 5) * 5 - 0.01, stock, reorder, random.choice(suppliers)])
        pid += 1

with open("data/products.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["product_id", "name", "category", "price", "stock", "reorder_level", "supplier"]); w.writerows(products)

extra = [{"product_id": "P031", "name": "Laptop Sleeve 14in", "category": "Electronics", "price": 649.0, "stock": 35, "reorder_level": 10, "supplier": "Apex Distributors"},
         {"product_id": "P032", "name": "Mixed Nuts 500g", "category": "Grocery", "price": 399.0, "stock": 6, "reorder_level": 15, "supplier": "BrightLine Traders"},
         {"product_id": "P033", "name": "Whiteboard Marker Set", "category": "Stationery", "price": 149.0, "stock": 52, "reorder_level": 12, "supplier": "Northgate Supply"},
         {"product_id": "P034", "name": "Foam Roller", "category": "Fitness", "price": 799.0, "stock": 18, "reorder_level": 8, "supplier": "Zenith Imports"}]
with open("data/products.json", "w") as f:
    json.dump({"products": extra}, f, indent=2)

# sales Jan-Aug 2026, with NO sales in April (demonstrates the empty-month case)
weights = [random.choice([1, 1, 2, 3, 5, 8]) for _ in products]
days = [date(2026, 1, 1) + timedelta(d) for d in range(0, 243)]
days = [d for d in days if d.month != 4]
sales = []
for i in range(1, 701):
    p = random.choices(products, weights)[0]
    d = random.choice(days)
    sales.append([f"S{i:05d}", p[0], random.choices([1, 2, 3, 4, 5], [45, 25, 15, 10, 5])[0], d.isoformat(),
                  p[3], random.choices([0, 5, 10], [75, 15, 10])[0]])
sales.sort(key=lambda r: r[3])
for n, r in enumerate(sales, 1):
    r[0] = f"S{n:05d}"
with open("data/sales.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["sale_id", "product_id", "quantity", "sale_date", "unit_price", "discount_pct"]); w.writerows(sales)

jsales = [{"sale_id": f"J{i:04d}", "product_id": random.choice([p[0] for p in products] + ["P031", "P033"]),
           "quantity": random.randint(1, 4), "date": f"2026-09-{random.randint(1, 28):02d}", "discount_pct": random.choice([0, 0, 5])}
          for i in range(1, 16)]
with open("data/sales.json", "w") as f:
    json.dump({"sales": jsales}, f, indent=2)

# ---- messy files: every problem case from the brief
with open("data/products_messy.csv", "w", newline="") as f:
    f.write("product_id,name,category,price,stock,reorder_level,supplier\n"
            "P101,Travel Mug,Home,349.00,40,10,Urban Wholesale\n"          # valid
            "P101,Travel Mug Duplicate,Home,349.00,40,10,Urban Wholesale\n"  # duplicate product
            "P102,Pencil Case,Stationery,,25,10,Northgate Supply\n"         # missing price
            "P103,Dumbbell 2kg,Fitness,-499,10,5,Zenith Imports\n"          # negative price
            "P104,Rubber Band Ball,Stationery,abc,10,5,\n"                  # price not a number
            "P105,,Home,99.00,10,5,\n"                                      # blank name
            "P 106!,Bad Id Item,Home,99.00,10,5,\n"                         # invalid product id
            "P107,Gift Card,Home,500.00,-3,5,\n"                            # negative stock
            "P108,Desk Lamp,Home,899.00,12,5,Apex Distributors\n")          # valid
with open("data/sales_messy.csv", "w", newline="") as f:
    f.write("sale_id,product_id,quantity,sale_date,unit_price,discount_pct\n"
            "M0001,P001,2,2026-09-05,,0\n"          # valid
            "M0002,P999,1,2026-09-06,,0\n"          # unknown product ID
            "M0003,P002,-4,2026-09-07,,0\n"         # negative quantity
            "M0004,P003,0,2026-09-07,,0\n"          # zero quantity
            "M0005,P004,1,2026-13-45,,0\n"          # invalid date
            "M0006,P005,1,tomorrow,,0\n"            # invalid date text
            "M0001,P006,1,2026-09-08,,0\n"          # duplicate sale id
            "M0007,P007,2.5,2026-09-08,,0\n"        # fractional quantity
            "M0008,P008,1,2026-09-09,,150\n"        # discount over 100
            "M0009,P009,1,,,0\n"                    # missing date
            "M0010,P010,3,12/09/2026,,10\n")        # valid (DD/MM/YYYY, 10% discount)
print(len(products), "products,", len(sales), "sales written; messy files created")
