import unittest

import pandas as pd

from src.transform import transform


def make_rows():
    return pd.DataFrame({
        "InvoiceNo": ["1001", "1001", "C1002", "1003", "1004"],
        "StockCode": ["A", "A", "B", "C", "D"],
        "Description": ["Mug ", "Mug ", "Hat", "Pen", "Cup"],
        "Quantity": [2, 2, -1, 3, 5],
        "InvoiceDate": pd.to_datetime(["2011-01-05"] * 5),
        "UnitPrice": [2.0, 2.0, 5.0, 1.5, 4.0],
        "CustomerID": [111.0, 111.0, 222.0, None, 444.0],
        "Country": ["UK"] * 5,
    })


class TestTransform(unittest.TestCase):
    def setUp(self):
        self.clean, self.rejected = transform(make_rows())

    def test_duplicates_removed(self):
        self.assertEqual(len(self.clean) + len(self.rejected), 4)

    def test_cancelled_invoice_rejected(self):
        row = self.rejected[self.rejected["InvoiceNo"] == "C1002"]
        self.assertEqual(row["reject_reason"].iloc[0], "cancelled invoice")

    def test_missing_customer_rejected(self):
        row = self.rejected[self.rejected["InvoiceNo"] == "1003"]
        self.assertEqual(row["reject_reason"].iloc[0], "missing customer")

    def test_revenue_calculated(self):
        row = self.clean[self.clean["InvoiceNo"] == "1001"]
        self.assertEqual(row["Revenue"].iloc[0], 4.0)

    def test_description_stripped(self):
        self.assertIn("Mug", self.clean["Description"].values)


if __name__ == "__main__":
    unittest.main()