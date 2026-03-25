from __future__ import annotations

import os
from sqlalchemy import create_engine, text
import pandas as pd


def build_engine(username: str, password: str):
    db_host = os.getenv("DB_HOST", "postgres")
    db_port = os.getenv("DB_PORT", "5432")
    db_name = os.getenv("DB_NAME", "analytics")

    return create_engine(
        f"postgresql+psycopg2://{username}:{password}@{db_host}:{db_port}/{db_name}",
        pool_pre_ping=True,
    )


def ensure_tables(engine) -> None:
    ddl = '''
    CREATE TABLE IF NOT EXISTS posts_curated (
        post_id BIGINT PRIMARY KEY,
        user_id BIGINT NOT NULL,
        title TEXT NOT NULL,
        body TEXT NOT NULL,
        title_length INTEGER NOT NULL,
        body_length INTEGER NOT NULL,
        word_count INTEGER NOT NULL,
        ingested_at TIMESTAMP NOT NULL
    );

    CREATE TABLE IF NOT EXISTS user_post_summary (
        user_id BIGINT PRIMARY KEY,
        total_posts INTEGER NOT NULL,
        avg_title_length NUMERIC(10,2) NOT NULL,
        avg_body_length NUMERIC(10,2) NOT NULL,
        total_words BIGINT NOT NULL,
        refreshed_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    '''
    with engine.begin() as conn:
        conn.execute(text(ddl))


def load_posts(df: pd.DataFrame, engine) -> None:
    ensure_tables(engine)

    upsert_sql = text(
        '''
        INSERT INTO posts_curated (
            post_id, user_id, title, body, title_length, body_length, word_count, ingested_at
        ) VALUES (
            :post_id, :user_id, :title, :body, :title_length, :body_length, :word_count, :ingested_at
        )
        ON CONFLICT (post_id) DO UPDATE
        SET user_id = EXCLUDED.user_id,
            title = EXCLUDED.title,
            body = EXCLUDED.body,
            title_length = EXCLUDED.title_length,
            body_length = EXCLUDED.body_length,
            word_count = EXCLUDED.word_count,
            ingested_at = EXCLUDED.ingested_at
        '''
    )

    with engine.begin() as conn:
        for row in df.to_dict(orient="records"):
            conn.execute(upsert_sql, row)


def build_summary(engine) -> None:
    summary_sql = text(
        '''
        INSERT INTO user_post_summary (
            user_id, total_posts, avg_title_length, avg_body_length, total_words, refreshed_at
        )
        SELECT
            user_id,
            COUNT(*) AS total_posts,
            AVG(title_length) AS avg_title_length,
            AVG(body_length) AS avg_body_length,
            SUM(word_count) AS total_words,
            CURRENT_TIMESTAMP AS refreshed_at
        FROM posts_curated
        GROUP BY user_id
        ON CONFLICT (user_id) DO UPDATE
        SET total_posts = EXCLUDED.total_posts,
            avg_title_length = EXCLUDED.avg_title_length,
            avg_body_length = EXCLUDED.avg_body_length,
            total_words = EXCLUDED.total_words,
            refreshed_at = EXCLUDED.refreshed_at
        '''
    )

    with engine.begin() as conn:
        conn.execute(summary_sql)
