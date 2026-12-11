import sqlite3
from pathlib import Path


def load(clean, rejected, db_path):
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)

    customers = clean[["CustomerID", "Country"]].drop_duplicates("CustomerID")
    products = clean[["StockCode", "Description"]].drop_duplicates("StockCode")

    facts = clean[
        ["InvoiceNo", "StockCode", "CustomerID", "InvoiceDate",
         "InvoiceMonth", "Quantity", "UnitPrice", "Revenue"]
    ].copy()
    facts["InvoiceDate"] = facts["InvoiceDate"].astype(str)

    rejected = rejected.copy()
    rejected["InvoiceDate"] = rejected["InvoiceDate"].astype(str)

    customers.to_sql("dim_customer", conn, if_exists="replace", index=False)
    products.to_sql("dim_product", conn, if_exists="replace", index=False)
    facts.to_sql("fact_sales", conn, if_exists="replace", index=False)
    rejected.to_sql("rejected_rows", conn, if_exists="replace", index=False)

    conn.close()