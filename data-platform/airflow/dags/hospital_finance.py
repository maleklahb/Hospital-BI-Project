from datetime import datetime, timezone

from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT = "/opt/airflow/project"
BIN = "/opt/airflow/bi/bin"

with DAG(
    "hospital_finance",
    start_date=datetime(2024, 1, 1, tzinfo=timezone.utc),
    schedule="@daily",
    catchup=False,
    max_active_runs=1,
) as dag:
    load = BashOperator(
        task_id="load_csv",
        bash_command=f"{BIN}/python loader/load.py input/hospitals.csv",
        cwd=PROJECT,
    )
    build = BashOperator(
        task_id="dbt_build",
        bash_command=f"{BIN}/dbt build --profiles-dir .",
        cwd=f"{PROJECT}/dbt",
    )
    load >> build
