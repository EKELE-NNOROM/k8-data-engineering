from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from app.config import PROCESSED_DIR

REQUIRED_COLUMNS = [
    "order_id",
    "customer_id",
    "order_ts",
    "country_code",
    "currency",
    "order_amount",
    "item_count",
    "status",
    "payment_method",
]


def transform_orders(raw_file: str) -> str:
    raw_path = Path(raw_file)

    with raw_path.open("r", encoding="utf-8") as f:
        payload = json.load(f)

    records = payload.get("records", [])
    df = pd.DataFrame(records)

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df = df[REQUIRED_COLUMNS].copy()

    df["order_ts"] = pd.to_datetime(df["order_ts"], errors="coerce", utc=True)
    df["order_date"] = df["order_ts"].dt.date
    df["country_code"] = df["country_code"].astype(str).str.upper().str.strip()
    df["currency"] = df["currency"].astype(str).str.upper().str.strip()
    df["status"] = df["status"].astype(str).str.lower().str.strip()
    df["payment_method"] = df["payment_method"].astype(str).str.lower().str.strip()

    df["order_amount"] = pd.to_numeric(df["order_amount"], errors="coerce")
    df["item_count"] = pd.to_numeric(df["item_count"], errors="coerce").fillna(0).astype(int)

    df = df.drop_duplicates(subset=["order_id"], keep="last")
    df = df.dropna(subset=["order_id", "customer_id", "order_ts", "order_amount"])
    df = df[df["order_amount"] >= 0]
    df = df[df["item_count"] >= 0]

    output_path = PROCESSED_DIR / f"{raw_path.stem}_curated.parquet"
    df.to_parquet(output_path, index=False)

    print(f"[transform] wrote curated data to {output_path}")
    return str(output_path)
