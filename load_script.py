import logging
import sys
import urllib
import pyodbc
from sqlalchemy import create_engine
from extract_script import extract_used_cars

# إعداد نفس نظام السجلات المستخدم في المشروع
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

# بيانات الاتصال بقاعدة البيانات (عدّل كلمة المرور واسم المستخدم إذا لزم)
SERVER = r"host.docker.internal\SQLEXPRESS"
DATABASE = "used_cars_dw"
USERNAME = "sa"
PASSWORD = "YourPassword"


def _get_connection_string() -> str:
    return (
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={SERVER};"
        f"DATABASE={DATABASE};"
        f"UID={USERNAME};"
        f"PWD={PASSWORD};"
        "TrustServerCertificate=yes;"
    )


def load_cleaned_to_staging(cleaned_path: str = "/opt/airflow/data/used_cars_cleaned.csv"):
    """قراءة الملف النظيف ورفعه إلى جدول raw_used_cars في SQL Server"""
    try:
        df_clean = extract_used_cars(cleaned_path)
        params = urllib.parse.quote_plus(_get_connection_string())
        engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")

        logger.info("Loading cleaned data into dbo.raw_used_cars...")
        df_clean.to_sql(name="raw_used_cars", con=engine, if_exists="replace", index=False)
        logger.info(f"Successfully loaded {len(df_clean)} cleaned rows into dbo.raw_used_cars.")
    except Exception as e:
        logger.error(f"Failed to load cleaned data to staging: {e}")
        raise


def build_data_warehouse(sql_path: str = "/opt/airflow/sql/data_warehouse.sql"):
    """تنفيذ سكربت الـ Star Schema لتحديث جداول الأبعاد والحقائق"""
    try:
        logger.info(f"Reading Data Warehouse SQL script from: {sql_path}")
        with open(sql_path, "r", encoding="utf-8") as f:
            sql_script = f.read()

        conn = pyodbc.connect(_get_connection_string())
        cursor = conn.cursor()
        logger.info("Executing Star Schema DDL/DML script...")
        cursor.execute(sql_script)
        conn.commit()
        cursor.close()
        conn.close()
        logger.info("Data Warehouse (Dim_Car, Dim_Ownership, Fact_Car_Sales) updated successfully.")
    except Exception as e:
        logger.error(f"Failed to build Data Warehouse: {e}")
        raise