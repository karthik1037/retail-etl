import sqlite3
from pathlib import Path

INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_fact_customer ON fact_sales(CustomerID)",
    "CREATE INDEX IF NOT EXISTS idx_fact_product ON fact_sales(StockCode)",
    "CREATE INDEX IF NOT EXISTS idx_fact_month ON fact_sales(InvoiceMonth)",
]


def load(clean, rejected, db_path):
    """Write the star schema and the rejected-rows audit table to SQLite.

    Tables are rebuilt on every run. Returns the row count of each table so the
    caller can check what was actually stored.
    """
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

    for statement in INDEXES:
        conn.execute(statement)
    conn.commit()

    counts = {
        table: conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        for table in ("dim_customer", "dim_product", "fact_sales", "rejected_rows")
    }
    conn.close()
    return counts
