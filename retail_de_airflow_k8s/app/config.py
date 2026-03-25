from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(os.getenv("PROJECT_BASE_DIR", "/opt/airflow"))

RAW_DIR = Path(os.getenv("RAW_DIR", BASE_DIR / "data" / "raw"))
PROCESSED_DIR = Path(os.getenv("PROCESSED_DIR", BASE_DIR / "data" / "processed"))

RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

SOURCE_API_URL = os.getenv("SOURCE_API_URL", "http://localhost:9000/orders")

WAREHOUSE_DB_HOST = os.getenv("WAREHOUSE_DB_HOST", "localhost")
WAREHOUSE_DB_PORT = int(os.getenv("WAREHOUSE_DB_PORT", "5432"))
WAREHOUSE_DB_NAME = os.getenv("WAREHOUSE_DB_NAME", "analytics")
WAREHOUSE_DB_USER = os.getenv("WAREHOUSE_DB_USER", "analytics_user")
WAREHOUSE_DB_PASSWORD = os.getenv("WAREHOUSE_DB_PASSWORD", "analytics_pass")


def warehouse_sqlalchemy_url() -> str:
    return (
        f"postgresql+psycopg2://{WAREHOUSE_DB_USER}:{WAREHOUSE_DB_PASSWORD}"
        f"@{WAREHOUSE_DB_HOST}:{WAREHOUSE_DB_PORT}/{WAREHOUSE_DB_NAME}"
    )
