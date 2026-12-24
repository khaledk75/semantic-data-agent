from datetime import datetime, timezone
from pathlib import Path

from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator


ROOT = Path(__file__).resolve().parents[2]


with DAG(
    dag_id="sda_evaluation_pipeline",
    description="Evaluation de la qualite des reponses IA",
    start_date=datetime(2026, 1, 1, tzinfo=timezone.utc),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    tags=["semantic-data-agent", "llmops", "evaluation"]
) as dag:

    evaluate_agent = BashOperator(
        task_id="evaluate_agent",
        cwd=str(ROOT),
        bash_command="./.venv/bin/python -m scripts.evaluate_agent",
        do_xcom_push=False
    )