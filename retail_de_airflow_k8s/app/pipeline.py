from __future__ import annotations

from app.db import create_tables
from app.extract import extract_orders
from app.transform import transform_orders
from app.load import load_raw_to_postgres, load_curated_to_postgres, build_daily_sales_mart
from app.quality import run_quality_checks


def run_pipeline() -> None:
    create_tables()
    raw_file = extract_orders(limit=100)
    load_raw_to_postgres(raw_file)
    curated_file = transform_orders(raw_file)
    load_curated_to_postgres(curated_file)
    build_daily_sales_mart()
    run_quality_checks()
    print("pipeline completed successfully")


if __name__ == "__main__":
    run_pipeline()
