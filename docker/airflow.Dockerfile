
FROM apache/airflow:3.4.0-python3.12

USER airflow

RUN pip install --no-cache-dir \
    "apache-airflow==3.4.0" \
    "apache-airflow-providers-docker" \
    "apache-airflow-providers-fab" \
    --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-3.4.0/constraints-3.12.txt"
