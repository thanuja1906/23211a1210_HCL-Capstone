"""One-command demo setup: creates retail.db and loads the clean sample files."""
import os
import sys

from data_loader import load_products, load_sales
from logging_config import setup_logging
from repository import RetailRepository

setup_logging()
db = sys.argv[1] if len(sys.argv) > 1 else "retail.db"
if os.path.exists(db):
    os.remove(db)
repo = RetailRepository(db)
for rep in (load_products("data/products.csv", repo), load_products("data/products.json", repo),
            load_sales("data/sales.csv", repo), load_sales("data/sales.json", repo)):
    print(rep)
print(f"Done. Database: {db}  ->  now run: python main.py   or   streamlit run streamlit_app.py")
