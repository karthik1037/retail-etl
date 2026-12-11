import sqlite3
from src.extract import extract
from src.transform import transform
from src.load import load

raw = extract("data/raw/Online Retail.xlsx")
clean, rejected = transform(raw)
load(clean, rejected, "data/retail.db")

conn = sqlite3.connect("data/retail.db")
for table in ["dim_customer", "dim_product", "fact_sales", "rejected_rows"]:
    count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(table, count)
conn.close()