from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from app.db import engine


def load_raw_to_postgres(raw_file: str) -> int:
    raw_path = Path(raw_file)

    with raw_path.open("r", encoding="utf-8") as f:
        payload = json.load(f)

    records = payload.get("records", [])
    loaded = 0

    with engine.begin() as conn:
        for record in records:
            conn.execute(
                text(
                    """
                    INSERT INTO orders_raw (order_id, payload)
                    VALUES (:order_id, CAST(:payload AS JSONB))
                    ON CONFLICT (order_id) DO UPDATE
                    SET payload = EXCLUDED.payload,
                        ingested_at = CURRENT_TIMESTAMP
                    """
                ),
                {"order_id": record["order_id"], "payload": json.dumps(record)},
            )
            loaded += 1

    print(f"[load_raw] upserted {loaded} raw records")
    return loaded


def load_curated_to_postgres(curated_file: str) -> int:
    curated_path = Path(curated_file)
    df = pd.read_parquet(curated_path)
    loaded = 0

    with engine.begin() as conn:
        for row in df.to_dict(orient="records"):
            conn.execute(
                text(
                    """
                    INSERT INTO orders_curated (
                        order_id,
                        customer_id,
                        order_ts,
                        order_date,
                        country_code,
                        currency,
                        order_amount,
                        item_count,
                        status,
                        payment_method
                    )
                    VALUES (
                        :order_id,
                        :customer_id,
                        :order_ts,
                        :order_date,
                        :country_code,
                        :currency,
                        :order_amount,
                        :item_count,
                        :status,
                        :payment_method
                    )
                    ON CONFLICT (order_id) DO UPDATE
                    SET customer_id = EXCLUDED.customer_id,
                        order_ts = EXCLUDED.order_ts,
                        order_date = EXCLUDED.order_date,
                        country_code = EXCLUDED.country_code,
                        currency = EXCLUDED.currency,
                        order_amount = EXCLUDED.order_amount,
                        item_count = EXCLUDED.item_count,
                        status = EXCLUDED.status,
                        payment_method = EXCLUDED.payment_method,
                        updated_at = CURRENT_TIMESTAMP
                    """
                ),
                row,
            )
            loaded += 1

    print(f"[load_curated] upserted {loaded} curated records")
    return loaded


def build_daily_sales_mart() -> None:
    sql = """
    INSERT INTO daily_sales_mart (
        order_date,
        country_code,
        total_orders,
        total_revenue,
        avg_order_value,
        total_items
    )
    SELECT
        order_date,
        country_code,
        COUNT(*) AS total_orders,
        SUM(order_amount) AS total_revenue,
        AVG(order_amount) AS avg_order_value,
        SUM(item_count) AS total_items
    FROM orders_curated
    WHERE status != 'cancelled'
    GROUP BY order_date, country_code
    ON CONFLICT (order_date, country_code) DO UPDATE
    SET total_orders = EXCLUDED.total_orders,
        total_revenue = EXCLUDED.total_revenue,
        avg_order_value = EXCLUDED.avg_order_value,
        total_items = EXCLUDED.total_items
    """

    with engine.begin() as conn:
        conn.execute(text(sql))

    print("[mart] refreshed daily_sales_mart")
