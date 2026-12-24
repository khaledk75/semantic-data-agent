from datetime import datetime, timezone
from pathlib import Path

from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator


ROOT = Path(__file__).resolve().parents[2]


with DAG(
    dag_id="sda_warehouse_pipeline",
    description="Ingestion BigQuery et transformations dbt",
    start_date=datetime(2026, 1, 1, tzinfo=timezone.utc),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    tags=["semantic-data-agent", "bigquery", "dbt"]
) as dag:

    load_bigquery = BashOperator(
        task_id="load_bigquery",
        cwd=str(ROOT),
        bash_command="./.venv/bin/python src/ingestion/load_bigquery.py",
        do_xcom_push=False
    )

    dbt_build = BashOperator(
        task_id="dbt_build",
        cwd=str(ROOT),
        bash_command="""
        set -euo pipefail

        BIGQUERY_PROJECT_ID=$(./.venv/bin/python -c \
          'from dotenv import dotenv_values; print(dotenv_values(".env")["BIGQUERY_PROJECT_ID"])')

        export BIGQUERY_PROJECT_ID

        ./.venv/bin/dbt build \
          --project-dir dbt_project \
          --profiles-dir dbt_project
        """,
        do_xcom_push=False
    )

    load_bigquery >> dbt_build