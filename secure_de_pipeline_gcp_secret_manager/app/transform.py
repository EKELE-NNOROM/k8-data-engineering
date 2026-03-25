from __future__ import annotations

import pandas as pd


def transform(df: pd.DataFrame) -> pd.DataFrame:
    required_cols = {"userId", "id", "title", "body"}
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns from source payload: {sorted(missing)}")

    out = df.copy()
    out = out.rename(columns={"userId": "user_id", "id": "post_id"})
    out["title"] = out["title"].astype(str).str.strip()
    out["body"] = out["body"].astype(str).str.strip()
    out["title_length"] = out["title"].str.len()
    out["body_length"] = out["body"].str.len()
    out["word_count"] = out["body"].str.split().str.len()
    out["ingested_at"] = pd.Timestamp.utcnow()

    return out[
        ["post_id", "user_id", "title", "body", "title_length", "body_length", "word_count", "ingested_at"]
    ]
