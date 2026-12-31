"""DAG Airflow untuk pantau gempa. Isinya sama dengan `make semua`, dipecah supaya yang gagal bisa diulang sendiri.

Uji tanpa scheduler:  airflow dags test pantau_gempa 2026-12-31
"""
from datetime import datetime, timedelta
from pathlib import Path

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

PROYEK = str(Path(__file__).resolve().parents[3])

with DAG(
    dag_id="pantau_gempa",
    start_date=datetime(2026, 12, 1),
    schedule="0 6 * * *",
    catchup=False,
    max_active_runs=1,  # DuckDB hanya menerima satu penulis
    default_args={"retries": 3, "retry_delay": timedelta(minutes=5)},
    tags=["portofolio"],
):
    langkah = [BashOperator(task_id=t, bash_command=f"make {t}", cwd=PROYEK) for t in ("ingest", "dbt", "laporan")]
    langkah[0] >> langkah[1] >> langkah[2]
