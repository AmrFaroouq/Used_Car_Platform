import sys
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator

# إضافة مجلد السكربتات لمسار بايثون داخل الحاوية
sys.path.insert(0, "/opt/airflow/scripts")

from extract_script import run_extract_and_load
from transformation_script import transform_used_cars
from load_script import load_cleaned_to_staging, build_data_warehouse

default_args = {
    "owner": "mahmoud",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="used_cars_etl_dw_pipeline",
    default_args=default_args,
    start_date=datetime(2026, 11, 1),
    schedule="@daily",
    catchup=False,
) as dag:

    extract_task = PythonOperator(
        task_id="extract_and_load_raw",
        python_callable=run_extract_and_load,
    )

    transform_task = PythonOperator(
        task_id="transform_data",
        python_callable=transform_used_cars,
        op_kwargs={
            "input_path": "/opt/airflow/data/pre-owned cars.csv",
            "output_path": "/opt/airflow/data/used_cars_cleaned.csv",
        },
    )

    load_staging_task = PythonOperator(
        task_id="load_cleaned_staging",
        python_callable=load_cleaned_to_staging,
        op_kwargs={"cleaned_path": "/opt/airflow/data/used_cars_cleaned.csv"},
    )

    build_dw_task = PythonOperator(
        task_id="build_data_warehouse",
        python_callable=build_data_warehouse,
        op_kwargs={"sql_path": "/opt/airflow/sql/data_warehouse.sql"},
    )

    extract_task >> transform_task >> load_staging_task >> build_dw_task