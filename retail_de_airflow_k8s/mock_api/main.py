from __future__ import annotations

from datetime import datetime, timedelta, timezone
import random

from fastapi import FastAPI, Query

app = FastAPI(title="Mock Orders API", version="1.0.0")

COUNTRIES = ["CA", "US", "GB"]
CURRENCIES = {"CA": "CAD", "US": "USD", "GB": "GBP"}
STATUSES = ["placed", "paid", "fulfilled", "cancelled"]
PAYMENT_METHODS = ["visa", "mastercard", "paypal", "amex"]


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/orders")
def get_orders(limit: int = Query(default=50, ge=1, le=1000)) -> dict:
    now = datetime.now(timezone.utc)
    records = []

    for i in range(limit):
        country = random.choice(COUNTRIES)
        amount = round(random.uniform(15.0, 800.0), 2)
        item_count = random.randint(1, 8)

        record = {
            "order_id": f"ORD-{now.strftime('%Y%m%d')}-{i}",
            "customer_id": f"CUST-{random.randint(1000, 9999)}",
            "order_ts": (now - timedelta(minutes=random.randint(0, 7 * 24 * 60))).isoformat(),
            "country_code": country,
            "currency": CURRENCIES[country],
            "order_amount": amount,
            "item_count": item_count,
            "status": random.choice(STATUSES),
            "payment_method": random.choice(PAYMENT_METHODS),
        }
        records.append(record)

    return {"records": records}
