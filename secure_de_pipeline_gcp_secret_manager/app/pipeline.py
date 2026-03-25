from __future__ import annotations

from extract import extract
from transform import transform
from load import build_engine, load_posts, build_summary
from secrets import get_db_credentials


def run_pipeline() -> None:
    username, password = get_db_credentials()
    engine = build_engine(username, password)

    raw_df = extract()
    curated_df = transform(raw_df)
    load_posts(curated_df, engine)
    build_summary(engine)

    print(f"Pipeline completed successfully. Loaded {len(curated_df)} curated records.")


if __name__ == "__main__":
    run_pipeline()
