from __future__ import annotations

from sqlalchemy import text

from app.db import engine


def run_quality_checks() -> None:
    checks = {
        "null_order_ids": "SELECT COUNT(*) FROM orders_curated WHERE order_id IS NULL",
        "null_customer_ids": "SELECT COUNT(*) FROM orders_curated WHERE customer_id IS NULL",
        "negative_order_amounts": "SELECT COUNT(*) FROM orders_curated WHERE order_amount < 0",
        "negative_item_counts": "SELECT COUNT(*) FROM orders_curated WHERE item_count < 0",
        "future_order_timestamps": "SELECT COUNT(*) FROM orders_curated WHERE order_ts > CURRENT_TIMESTAMP + INTERVAL '1 day'",
    }

    failures = {}

    with engine.begin() as conn:
        for check_name, sql in checks.items():
            count = conn.execute(text(sql)).scalar_one()
            if count > 0:
                failures[check_name] = count

    if failures:
        raise RuntimeError(f"data quality checks failed: {failures}")

    print("[quality] all checks passed")
