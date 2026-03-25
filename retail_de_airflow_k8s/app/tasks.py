from __future__ import annotations

from app.db import create_tables
from app.extract import extract_orders
from app.transform import transform_orders
from app.load import load_raw_to_postgres, load_curated_to_postgres, build_daily_sales_mart
from app.quality import run_quality_checks


def create_tables_task() -> None:
    create_tables()


def extract_orders_task(**context) -> str:
    raw_file = extract_orders(limit=100)
    context["ti"].xcom_push(key="raw_file", value=raw_file)
    return raw_file


def load_raw_task(**context) -> int:
    raw_file = context["ti"].xcom_pull(task_ids="extract_orders", key="raw_file")
    return load_raw_to_postgres(raw_file)


def transform_orders_task(**context) -> str:
    raw_file = context["ti"].xcom_pull(task_ids="extract_orders", key="raw_file")
    curated_file = transform_orders(raw_file)
    context["ti"].xcom_push(key="curated_file", value=curated_file)
    return curated_file


def load_curated_task(**context) -> int:
    curated_file = context["ti"].xcom_pull(task_ids="transform_orders", key="curated_file")
    return load_curated_to_postgres(curated_file)


def build_mart_task() -> None:
    build_daily_sales_mart()


def quality_checks_task() -> None:
    run_quality_checks()
