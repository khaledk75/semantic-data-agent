from datetime import datetime, timezone
from pathlib import Path

from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator


ROOT = Path(__file__).resolve().parents[2]


with DAG(
    dag_id="sda_rag_pipeline",
    description="Reconstruction de l'index RAG",
    start_date=datetime(2026, 1, 1, tzinfo=timezone.utc),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    tags=["semantic-data-agent", "rag", "faiss"]
) as dag:

    generate_embeddings = BashOperator(
        task_id="generate_embeddings",
        cwd=str(ROOT),
        bash_command="./.venv/bin/python -m scripts.test_embeddings",
        do_xcom_push=False
    )

    build_vector_index = BashOperator(
        task_id="build_vector_index",
        cwd=str(ROOT),
        bash_command="./.venv/bin/python -m scripts.test_vector_store",
        do_xcom_push=False
    )

    generate_embeddings >> build_vector_index