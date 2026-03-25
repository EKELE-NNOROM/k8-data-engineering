from __future__ import annotations

import os
from pathlib import Path
import requests
import pandas as pd


def extract() -> pd.DataFrame:
    source_url = os.getenv("SOURCE_API_URL", "https://jsonplaceholder.typicode.com/posts")
    timeout = int(os.getenv("SOURCE_API_TIMEOUT_SECONDS", "30"))

    response = requests.get(source_url, timeout=timeout)
    response.raise_for_status()

    data = response.json()
    if not isinstance(data, list):
        raise ValueError("Expected the source API to return a JSON array")

    return pd.DataFrame(data)
