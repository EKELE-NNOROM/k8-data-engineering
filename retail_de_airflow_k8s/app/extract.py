from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import requests

from app.config import RAW_DIR, SOURCE_API_URL


def extract_orders(limit: int = 100) -> str:
    response = requests.get(SOURCE_API_URL, params={"limit": limit}, timeout=30)
    response.raise_for_status()

    payload = response.json()
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output_path = RAW_DIR / f"orders_{timestamp}.json"

    with output_path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    print(f"[extract] wrote raw payload to {output_path}")
    return str(output_path)
