# Retail ETL Pipeline

A modular batch ETL pipeline in Python that loads the public UCI Online Retail dataset (541,909 transaction rows) from Excel into a SQLite star schema, with rule-based data quality validation, a rejected-records audit table, row-count reconciliation and automated tests.

## Pipeline

```
Online Retail.xlsx -> extract -> transform -> reconcile -> load (SQLite) -> SQL analysis
```

| Step | File | What it does |
|---|---|---|
| Extract | `src/extract.py` | Reads the Excel file with pandas; fails clearly if the file is missing |
| Transform | `src/transform.py` | Removes exact duplicates, trims text, applies reject rules (first matching rule wins), derives `Revenue` and `InvoiceMonth` |
| Validate | `src/validate.py` | Stops the run unless raw rows = duplicates + clean + rejected |
| Load | `src/load.py` | Rebuilds `fact_sales`, `dim_customer`, `dim_product` and `rejected_rows`, adds indexes, returns row counts |
| Run | `run_pipeline.py` | Runs the steps with logging, error handling and a check that stored counts match |
| Analyze | `sql/analysis.sql` | Joins, a CTE and window functions (`RANK`, `LAG`) |

### Data model

Star schema: `fact_sales` (one row per invoice line) joined to `dim_customer` (CustomerID, Country) and `dim_product` (StockCode, Description). Rows that fail validation go to `rejected_rows` with a `reject_reason`.

### Reject rules (applied in this order)

cancelled invoice, non-positive quantity, non-positive price, missing customer, missing description.

## Results (full dataset)

| Metric | Value |
|---|---|
| Rows extracted | 541,909 |
| Exact duplicates removed | 5,268 |
| Rejected rows | 143,949 (missing customer 132,186; cancelled invoice 9,251; non-positive quantity 1,336; non-positive price 1,176) |
| Clean rows in `fact_sales` | 392,692 |
| Customers / products | 4,338 / 3,665 |
| Orders / net revenue | 18,532 / 8,887,208.89 |
| Reconciliation | 5,268 + 392,692 + 143,949 = 541,909 |
| Runtime | about 10 to 17 seconds, depending on the machine |

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
mkdir -p data/raw   # put "Online Retail.xlsx" here (UCI Machine Learning Repository)
python run_pipeline.py
sqlite3 data/retail.db < sql/analysis.sql
```

## Tests

```bash
python -m unittest discover -s tests -v
```

19 tests cover every reject rule and the rule priority, duplicate removal, revenue and month derivation, text cleanup, reconciliation (balanced and unbalanced), and the load step (row counts, unique dimension keys, no orphan fact rows, indexes, repeatable rebuild). GitHub Actions runs them on every push.

## Limitations

Batch pipeline for a single file; tables are fully rebuilt on each run (no incremental loads); SQLite is used for portability.
