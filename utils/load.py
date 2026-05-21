import pandas as pd
import logging
from pathlib import Path

import gspread
from google.oauth2.service_account import Credentials

from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError


# =========================
# LOGGING
# =========================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# =========================
# PATH CONFIG
# =========================
BASE_DIR = Path(__file__).resolve().parent.parent

CSV_PATH = BASE_DIR / "products.csv"

# =========================
# GOOGLE SHEETS CONFIG
# =========================
GSHEET_LINK = "https://docs.google.com/spreadsheets/d/18YfbcjEC9daLYCh09CcRYj8oUTTLOW9b3BLhs50imOU/edit?usp=sharing"
SERVICE_FILE = "google-sheets-api.json"
SHEET_NAME = "Sheet1"

# =========================
# DATABASE CONFIG
# =========================
DB_URL = "postgresql+psycopg2://postgres:password@localhost:5432/products"
TABLE_NAME = "products_data"


# =========================
# PREPARE DATA
# =========================
def prepare_data(df):
    df = df.copy()

    if "timestamp" in df.columns:
        df["timestamp"] = df["timestamp"].astype(str)

    return df


# =========================
# SAVE CSV
# =========================
def save_csv(df):
    try:
        df.to_csv(CSV_PATH, index=False)
        logging.info(f"CSV saved → {CSV_PATH}")
        return True
    except Exception as e:
        logging.error(f"CSV error: {e}")
        return False


# =========================
# GOOGLE SHEETS CONNECT
# =========================
def connect_gsheet():
    try:
        scopes = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive"
        ]

        creds = Credentials.from_service_account_file(
            SERVICE_FILE,
            scopes=scopes
        )

        return gspread.authorize(creds)

    except Exception as e:
        logging.error(f"GSheets auth error: {e}")
        return None


# =========================
# SAVE TO GOOGLE SHEETS
# =========================
def save_gsheet(df):
    if not GSHEET_LINK:
        logging.warning("Google Sheets link kosong")
        return False

    client = connect_gsheet()
    if client is None:
        return False

    try:
        sheet_id = GSHEET_LINK.split("/d/")[1].split("/")[0]
        spreadsheet = client.open_by_key(sheet_id)

        try:
            ws = spreadsheet.worksheet(SHEET_NAME)
        except:
            ws = spreadsheet.add_worksheet(title=SHEET_NAME, rows=100, cols=20)

        ws.clear()

        data = [df.columns.tolist()] + df.astype(str).values.tolist()

        ws.update("A1", data)

        logging.info(f"Google Sheets updated → {len(df)} rows")
        return True

    except Exception as e:
        logging.error(f"GSheets error: {e}")
        return False


# =========================
# SAVE TO POSTGRES
# =========================
def save_postgres(df):
    try:
        engine = create_engine(DB_URL)

        df.to_sql(
            TABLE_NAME,
            engine,
            if_exists="append",
            index=False
        )

        logging.info(f"Postgres insert → {len(df)} rows")
        return True

    except SQLAlchemyError as e:
        logging.error(f"DB error: {e}")
        return False
    except Exception as e:
        logging.error(f"Unexpected DB error: {e}")
        return False


# =========================
# MAIN LOAD FUNCTION
# =========================
def load_data(df):
    df_ready = prepare_data(df)

    results = {
        "csv": save_csv(df_ready),
        "postgres": save_postgres(df_ready),
        "gsheets": save_gsheet(df_ready)
    }

    return results