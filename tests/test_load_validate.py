import os
import sqlite3
import tempfile
import unittest

import pandas as pd

from src.load import load
from src.transform import transform
from src.validate import reconcile


def sample_raw():
    return pd.DataFrame({
        "InvoiceNo": ["1001", "1001", "C1002", "1003", "1004", "1005"],
        "StockCode": ["A", "A", "B", "C", "D", "A"],
        "Description": ["Mug", "Mug", "Hat", "Pen", "Cup", "Mug"],
        "Quantity": [2, 2, -1, 3, 5, 1],
        "InvoiceDate": pd.to_datetime(["2011-01-05"] * 5 + ["2011-02-07"]),
        "UnitPrice": [2.0, 2.0, 5.0, 1.5, 4.0, 2.0],
        "CustomerID": [111.0, 111.0, 222.0, None, 444.0, 111.0],
        "Country": ["UK"] * 6,
    })


class TestReconcile(unittest.TestCase):
    def test_balanced_counts_pass(self):
        self.assertEqual(reconcile(10, 2, 5, 3), 10)

    def test_unbalanced_counts_raise(self):
        with self.assertRaises(ValueError):
            reconcile(10, 2, 5, 2)

    def test_pipeline_counts_reconcile_on_sample(self):
        raw = sample_raw()
        clean, rejected = transform(raw)
        self.assertEqual(reconcile(len(raw), int(raw.duplicated().sum()), len(clean), len(rejected)), len(raw))


class TestLoad(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.tmp.name, "nested", "retail.db")
        self.clean, self.rejected = transform(sample_raw())
        self.counts = load(self.clean, self.rejected, self.db)

    def tearDown(self):
        self.tmp.cleanup()

    def test_row_counts_match_transform_output(self):
        self.assertEqual(self.counts["fact_sales"], len(self.clean))
        self.assertEqual(self.counts["rejected_rows"], len(self.rejected))

    def test_dimensions_have_unique_keys(self):
        conn = sqlite3.connect(self.db)
        customers = conn.execute("SELECT COUNT(*), COUNT(DISTINCT CustomerID) FROM dim_customer").fetchone()
        products = conn.execute("SELECT COUNT(*), COUNT(DISTINCT StockCode) FROM dim_product").fetchone()
        conn.close()
        self.assertEqual(customers[0], customers[1])
        self.assertEqual(products[0], products[1])

    def test_every_fact_row_joins_to_both_dimensions(self):
        conn = sqlite3.connect(self.db)
        orphans = conn.execute(
            "SELECT COUNT(*) FROM fact_sales f "
            "LEFT JOIN dim_customer c ON f.CustomerID = c.CustomerID "
            "LEFT JOIN dim_product p ON f.StockCode = p.StockCode "
            "WHERE c.CustomerID IS NULL OR p.StockCode IS NULL").fetchone()[0]
        conn.close()
        self.assertEqual(orphans, 0)

    def test_indexes_created(self):
        conn = sqlite3.connect(self.db)
        names = {r[1] for r in conn.execute("PRAGMA index_list(fact_sales)")}
        conn.close()
        self.assertTrue({"idx_fact_customer", "idx_fact_product", "idx_fact_month"} <= names)

    def test_rerun_rebuilds_tables_without_duplicating_rows(self):
        again = load(self.clean, self.rejected, self.db)
        self.assertEqual(again, self.counts)


if __name__ == "__main__":
    unittest.main()
