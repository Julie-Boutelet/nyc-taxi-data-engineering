
import os
from datetime import datetime, timedelta

from airflow import DAG
from airflow.providers.docker.operators.docker import DockerOperator
from docker.types import Mount


# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_HOST_DIR = os.environ["PROJECT_HOST_DIR"]

SPARK_IMAGE = "nyc-taxi-spark:latest"

DOCKER_MOUNTS = [
    Mount(
        source=f"{PROJECT_HOST_DIR}/src",
        target="/app/src",
        type="bind",
    ),
    Mount(
        source=f"{PROJECT_HOST_DIR}/data",
        target="/app/data",
        type="bind",
    ),
    Mount(
        source=f"{PROJECT_HOST_DIR}/logs",
        target="/app/logs",
        type="bind",
    ),
]


# --------------------------------------------------
# DEFAULT ARGUMENTS
# --------------------------------------------------

default_args = {
    "owner": "data-engineering",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=2),
}


# --------------------------------------------------
# DAG DEFINITION
# --------------------------------------------------

with DAG(
    dag_id="nyc_taxi_pipeline",
    description="NYC Yellow Taxi Bronze to Silver pipeline",
    default_args=default_args,
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["nyc-taxi", "pyspark", "medallion"],
) as dag:

    # ----------------------------------------------
    # TASK 1: BRONZE INGESTION
    # ----------------------------------------------

    bronze_ingestion = DockerOperator(
        task_id="bronze_ingestion",
        image=SPARK_IMAGE,
        container_name="nyc-taxi-bronze-{{ run_id | replace(':', '-') | replace('+', '-') }}",
        api_version="auto",
        auto_remove="success",
        docker_url="unix://var/run/docker.sock",
        network_mode="bridge",
        mounts=DOCKER_MOUNTS,
        working_dir="/app",
        command="spark-submit src/ingestion/ingest_yellow_taxi.py",
        environment={
            "PYSPARK_PYTHON": "python3",
            "JAVA_HOME": "/usr/lib/jvm/java-17-openjdk-amd64",
            "PYTHONUNBUFFERED": "1",
        },
        mount_tmp_dir=False,
    )

    # ----------------------------------------------
    # TASK 2: SILVER TRANSFORMATION
    # ----------------------------------------------

    silver_transformation = DockerOperator(
        task_id="silver_transformation",
        image=SPARK_IMAGE,
        container_name="nyc-taxi-silver-{{ run_id | replace(':', '-') | replace('+', '-') }}",
        api_version="auto",
        auto_remove="success",
        docker_url="unix://var/run/docker.sock",
        network_mode="bridge",
        mounts=DOCKER_MOUNTS,
        working_dir="/app",
        command="spark-submit src/transformations/silver_transformation.py",
        environment={
            "PYSPARK_PYTHON": "python3",
            "JAVA_HOME": "/usr/lib/jvm/java-17-openjdk-amd64",
            "PYTHONUNBUFFERED": "1",
        },
        mount_tmp_dir=False,
    )

    # ----------------------------------------------
    # TASK DEPENDENCY
    # ----------------------------------------------

    bronze_ingestion >> silver_transformation
