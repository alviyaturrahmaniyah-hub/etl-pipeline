import logging

from utils.extract import extract_data
from utils.transform import transform_data
from utils.load import load_data


# Setup logging global
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")


def run_etl():
    """Menjalankan seluruh proses ETL."""
    logging.info("ETL pipeline started")

    # =====================
    # EXTRACT
    # =====================
    logging.info("Step 1: Extracting data")
    raw_df = extract_data()

    if raw_df is None or raw_df.empty:
        logging.error("Extraction failed or returned empty data")
        return

    logging.info(f"Extracted {len(raw_df)} rows")

    # =====================
    # TRANSFORM
    # =====================
    logging.info("Step 2: Transforming data")
    clean_df = transform_data(raw_df)

    if clean_df is None or clean_df.empty:
        logging.error("Transformation failed or returned empty data")
        return

    logging.info(f"Transformed into {len(clean_df)} clean rows")

    # =====================
    # LOAD
    # =====================
    logging.info("Step 3: Loading data")
    result = load_data(clean_df)

    logging.info(f"Load result: {result}")
    logging.info("ETL pipeline finished")


if __name__ == "__main__":
    run_etl()