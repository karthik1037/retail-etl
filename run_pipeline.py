import logging
import time

from src.extract import extract
from src.transform import transform
from src.load import load
from src.validate import reconcile

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
log = logging.getLogger("pipeline")

INPUT_FILE = "data/raw/Online Retail.xlsx"
DB_FILE = "data/retail.db"


def main():
    start = time.time()
    log.info("Pipeline started")
    try:
        raw = extract(INPUT_FILE)
        log.info("Extracted %d rows", len(raw))
        duplicates = int(raw.duplicated().sum())

        clean, rejected = transform(raw)
        log.info("Duplicates removed: %d | Clean rows: %d | Rejected rows: %d",
                 duplicates, len(clean), len(rejected))
        for reason, count in rejected["reject_reason"].value_counts().items():
            log.info("  rejected - %s: %d", reason, count)

        total = reconcile(len(raw), duplicates, len(clean), len(rejected))
        log.info("Reconciliation passed: %d rows accounted for", total)

        counts = load(clean, rejected, DB_FILE)
        if counts["fact_sales"] != len(clean) or counts["rejected_rows"] != len(rejected):
            raise ValueError(f"Loaded row counts differ from transform output: {counts}")
        log.info("Loaded into %s: %s", DB_FILE, counts)
    except Exception:
        log.exception("Pipeline failed")
        raise

    log.info("Pipeline finished in %.1f seconds", time.time() - start)


if __name__ == "__main__":
    main()
