from __future__ import annotations

from sqlalchemy import create_engine, text

from app.config import warehouse_sqlalchemy_url

engine = create_engine(warehouse_sqlalchemy_url(), pool_pre_ping=True)


def create_tables() -> None:
    ddl_statements = [
        """
        CREATE TABLE IF NOT EXISTS orders_raw (
            order_id TEXT PRIMARY KEY,
            payload JSONB NOT NULL,
            ingested_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS orders_curated (
            order_id TEXT PRIMARY KEY,
            customer_id TEXT NOT NULL,
            order_ts TIMESTAMP NOT NULL,
            order_date DATE NOT NULL,
            country_code TEXT,
            currency TEXT,
            order_amount NUMERIC(12,2) NOT NULL,
            item_count INTEGER NOT NULL,
            status TEXT NOT NULL,
            payment_method TEXT,
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS daily_sales_mart (
            order_date DATE NOT NULL,
            country_code TEXT NOT NULL,
            total_orders INTEGER NOT NULL,
            total_revenue NUMERIC(14,2) NOT NULL,
            avg_order_value NUMERIC(14,2) NOT NULL,
            total_items INTEGER NOT NULL,
            PRIMARY KEY (order_date, country_code)
        )
        """,
    ]

    with engine.begin() as conn:
        for ddl in ddl_statements:
            conn.execute(text(ddl))
