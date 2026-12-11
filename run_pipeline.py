import logging
import time

from src.extract import extract
from src.transform import transform
from src.load import load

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

        clean, rejected = transform(raw)
        log.info("Clean rows: %d | Rejected rows: %d", len(clean), len(rejected))
        for reason, count in rejected["reject_reason"].value_counts().items():
            log.info("  rejected - %s: %d", reason, count)

        load(clean, rejected, DB_FILE)
        log.info("Loaded into %s", DB_FILE)
    except Exception:
        log.exception("Pipeline failed")
        raise

    log.info("Pipeline finished in %.1f seconds", time.time() - start)


if __name__ == "__main__":
    main()