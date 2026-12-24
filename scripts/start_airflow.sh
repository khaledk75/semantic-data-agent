#!/usr/bin/env bash

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

source "$HOME/.venvs/semantic-data-agent-airflow/bin/activate"

export AIRFLOW_HOME="$ROOT/artifacts/airflow"
export AIRFLOW__CORE__DAGS_FOLDER="$ROOT/orchestration/dags"
export AIRFLOW__CORE__LOAD_EXAMPLES=False
export AIRFLOW__API__HOST=127.0.0.1
export AIRFLOW__API__PORT=8080


# Configuration legere
export AIRFLOW__CORE__PARALLELISM=1
export AIRFLOW__API__WORKERS=1
export AIRFLOW__DAG_PROCESSOR__PARSING_PROCESSES=1
export AIRFLOW__DAG_PROCESSOR__MIN_FILE_PROCESS_INTERVAL=120
export AIRFLOW__DAG_PROCESSOR__BUNDLE_REFRESH_CHECK_INTERVAL=60
export AIRFLOW__SCHEDULER__SCHEDULER_IDLE_SLEEP_TIME=5
export AIRFLOW__DAG_PROCESSOR__PRINT_STATS_INTERVAL=0


umask 077

exec airflow standalone