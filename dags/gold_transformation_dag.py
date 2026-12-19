
from datetime import datetime

from airflow import DAG
from airflow.providers.standard.operators.bash import BashOperator


with DAG(
    dag_id="olist_gold_transformation",
    description="Olist End-to-End Data Pipeline: Bronze to Gold",
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
    tags=["olist", "bronze", "silver", "gold", "data-quality"],
) as dag:

    validate_bronze = BashOperator(
        task_id="validate_bronze",
        bash_command=(
            "python /opt/airflow/scripts/bronze/validate_bronze.py"
        ),
    )

    silver_transformation = BashOperator(
        task_id="silver_transformation",
        bash_command=(
            "docker exec -u 0 olist-spark-master-new "
            "/opt/spark/bin/spark-submit "
            "--conf spark.jars.ivy=/tmp/ivy2 "
            "--packages org.postgresql:postgresql:42.7.4 "
            "/opt/olist/scripts/silver/silver_transformation.py"
        ),
    )

    gold_transformation = BashOperator(
        task_id="gold_transformation",
        bash_command=(
            "python /opt/airflow/scripts/gold/gold_transformation.py"
        ),
    )

    gold_data_quality = BashOperator(
        task_id="gold_data_quality",
        bash_command=(
            "python /opt/airflow/scripts/data_quality/gold_data_quality.py"
        ),
    )

    (
        validate_bronze
        >> silver_transformation
        >> gold_transformation
        >> gold_data_quality
    )
