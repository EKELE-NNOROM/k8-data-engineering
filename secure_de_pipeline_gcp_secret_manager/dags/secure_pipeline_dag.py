from __future__ import annotations

from datetime import datetime
from airflow import DAG
from airflow.operators.bash import BashOperator


with DAG(
    dag_id="secure_pipeline",
    start_date=datetime(2025, 1, 1),
    schedule="@daily",
    catchup=False,
    tags=["data-engineering", "secret-manager", "kubernetes"],
) as dag:
    run_pipeline = BashOperator(
        task_id="run_pipeline",
        bash_command="python /opt/project/app/pipeline.py",
    )

    run_pipeline
