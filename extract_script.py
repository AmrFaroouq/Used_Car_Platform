import logging
import sys
import urllib
import pandas as pd
from sqlalchemy import create_engine

# 1. إعداد الـ Logger في بداية الملف
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("/opt/airflow/logs/pipeline.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger("used_car_pipeline")


def extract_used_cars(file_path: str) -> pd.DataFrame:
    try:
        logger.info(f"Reading CSV file from: {file_path}")
        df = pd.read_csv(file_path)
        df.columns = df.columns.str.strip().str.replace(" ", "_").str.lower()
        df = df.replace("", None)
        logger.info(f"Successfully extracted {len(df)} rows.")
        return df
    except FileNotFoundError:
        logger.error(f"File not found at path: {file_path}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error during extraction: {e}")
        raise


def run_extract_and_load():
    file_path = "/opt/airflow/data/pre-owned cars.csv"
    df = extract_used_cars(file_path)

    server = r"host.docker.internal\SQLEXPRESS"
    database = "used_cars_dw"
    username = "sa"  # استبدله باسم مستخدم SQL Server لديك
    password = "YourPassword"  # استبدله بكلمة المرور

    params = urllib.parse.quote_plus(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={server};"
        f"DATABASE={database};"
        f"UID={username};"
        f"PWD={password};"
        "TrustServerCertificate=yes;"
    )

    try:
        logger.info("Connecting to SQL Server and loading raw_used_cars...")
        engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")
        df.to_sql(name="raw_used_cars", con=engine, if_exists="replace", index=False)
        logger.info("Data loaded successfully into raw_used_cars.")
    except Exception as e:
        logger.error(f"Failed to load data into SQL Server: {e}")
        raise


if __name__ == "__main__":
    run_extract_and_load()

