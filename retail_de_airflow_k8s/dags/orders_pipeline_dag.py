from __future__ import annotations

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator

from app.tasks import (
    create_tables_task,
    extract_orders_task,
    load_raw_task,
    transform_orders_task,
    load_curated_task,
    build_mart_task,
    quality_checks_task,
)

default_args = {
    "owner": "data-platform",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="orders_pipeline",
    description="Retail orders ETL pipeline with raw, curated, mart, and quality stages",
    default_args=default_args,
    start_date=datetime(2025, 1, 1),
    schedule="0 * * * *",
    catchup=False,
    tags=["data-engineering", "retail", "postgres"],
) as dag:
    create_tables = PythonOperator(
        task_id="create_tables",
        python_callable=create_tables_task,
    )

    extract_orders = PythonOperator(
        task_id="extract_orders",
        python_callable=extract_orders_task,
    )

    load_raw = PythonOperator(
        task_id="load_raw",
        python_callable=load_raw_task,
    )

    transform_orders = PythonOperator(
        task_id="transform_orders",
        python_callable=transform_orders_task,
    )

    load_curated = PythonOperator(
        task_id="load_curated",
        python_callable=load_curated_task,
    )

    build_daily_sales_mart = PythonOperator(
        task_id="build_daily_sales_mart",
        python_callable=build_mart_task,
    )

    run_quality_checks = PythonOperator(
        task_id="run_quality_checks",
        python_callable=quality_checks_task,
    )

    create_tables >> extract_orders >> load_raw >> transform_orders >> load_curated >> build_daily_sales_mart >> run_quality_checks
