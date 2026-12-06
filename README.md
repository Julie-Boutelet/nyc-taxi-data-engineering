
# NYC Yellow Taxi Data Engineering

A data engineering project using **PySpark, Docker, Apache Airflow and the Medallion Architecture** to process NYC Yellow Taxi trip data.

## Architecture

The project currently implements two layers:

- **Bronze:** Ingests raw NYC Yellow Taxi data and stores it in Parquet format.
- **Silver:** Cleans, validates and transforms Bronze data.
- **Gold:** Planned for a future iteration.

## Technology Stack

- Python
- Apache Spark / PySpark
- Apache Airflow 3.x
- Docker & Docker Compose
- PostgreSQL
- Parquet
- JupyterLab

## Project Structure

```text
nyc-taxi-data-engineering/
├── config/
├── dags/
├── data/
│   ├── raw/
│   ├── bronze/
│   ├── silver/
│   └── gold/
├── docker/
├── logs/
├── notebooks/
├── plugins/
├── src/
│   ├── ingestion/
│   ├── transformations/
│   └── analytics/
├── tests/
├── .env.example
├── .gitignore
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Prerequisites

- Docker
- Docker Compose
- Git

## Setup

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd nyc-taxi-data-engineering
```

Create the required directories:

```bash
mkdir -p dags logs/airflow plugins config/airflow
```

Create your environment file:

```bash
cp .env.example .env
```

Update `.env` with your local project path, Docker group ID and authentication secrets.

## Authentication & Secrets

Each user must generate their own authentication secrets.

Generate a secure secret:

```bash
openssl rand -hex 32
```

Configure your `.env` file with your own values for:

- `AIRFLOW__API_AUTH__JWT_SECRET`
- `AIRFLOW__API__SECRET_KEY`

Use consistent authentication settings across the relevant Airflow services. External API tokens must also be provided by each user when required.

**Never commit `.env` or expose real credentials on GitHub.**
