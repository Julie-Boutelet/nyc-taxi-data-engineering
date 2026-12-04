# NYC Yellow Taxi Data Engineering

A data engineering project using **PySpark, Docker, Apache Airflow and the Medallion Architecture** to process NYC Yellow Taxi trip data.

## Architecture

The project currently implements two stages:

1. **Bronze:** Ingests the raw NYC Yellow Taxi dataset and stores it in Parquet format.
2. **Silver:** Cleans, validates and transforms the Bronze data.

The Gold layer is planned for a future iteration.

## Technology Stack

- Python
- Apache Spark / PySpark
- Apache Airflow
- Docker and Docker Compose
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
│   ├── Dockerfile
│   └── airflow.Dockerfile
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

Create your local environment file:

```bash
cp .env.example .env
```

Update `.env` with your local project path and Docker group ID.

## Start Airflow

Initialize the Airflow database:

```bash
docker compose up airflow-init
```

Start the services:

```bash
docker compose up -d
```

Check the containers:

```bash
docker compose ps
```

Open the Airflow web interface:

http://localhost:8080

### Local Development Login

- **Username:** `airflow`
- **Password:** `airflow`

These are development credentials only. Change them before exposing Airflow to a network or using this setup outside a local development environment.

## Start JupyterLab

```bash
docker compose --profile dev up -d jupyter
```

Open:

http://localhost:8888

## Data Pipeline

The planned Airflow workflow is:

```text
Raw NYC Taxi Dataset
        |
        v
Bronze Ingestion
        |
        v
Bronze Parquet Data
        |
        v
Silver Transformation
        |
        v
Silver Parquet Data
```

## Dataset

This project uses the NYC Yellow Taxi trip dataset for January 2024.

Official source:

https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page

The raw dataset is not committed to GitHub. Download it separately and place it in the appropriate `data/raw/` directory.

## Security

- Never commit `.env` or real credentials.
- Do not commit raw or processed datasets.
- Use development credentials only on a local machine.
- Configure unique passwords and secure access before deployment.

## Future Improvements

- Implement the Gold layer.
- Add automated data-quality tests.
- Add pipeline monitoring and alerting.
- Improve logging and documentation.

## Author

NYC Yellow Taxi Data Engineering Project# NYC Yellow Taxi Data Engineering

A data engineering project using **PySpark, Docker, Apache Airflow and the Medallion Architecture** to process NYC Yellow Taxi trip data.

## Architecture

The project currently implements two stages:

1. **Bronze:** Ingests the raw NYC Yellow Taxi dataset and stores it in Parquet format.
2. **Silver:** Cleans, validates and transforms the Bronze data.

The Gold layer is planned for a future iteration.

## Technology Stack

- Python
- Apache Spark / PySpark
- Apache Airflow
- Docker and Docker Compose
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
│   ├── Dockerfile
│   └── airflow.Dockerfile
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

Create your local environment file:

```bash
cp .env.example .env
```

Update `.env` with your local project path and Docker group ID.

## Start Airflow

Initialize the Airflow database:

```bash
docker compose up airflow-init
```

Start the services:

```bash
docker compose up -d
```

Check the containers:

```bash
docker compose ps
```

Open the Airflow web interface:

http://localhost:8080

### Local Development Login

- **Username:** `airflow`
- **Password:** `airflow`

These are development credentials only. Change them before exposing Airflow to a network or using this setup outside a local development environment.

## Start JupyterLab

```bash
docker compose --profile dev up -d jupyter
```

Open:

http://localhost:8888

## Data Pipeline

The planned Airflow workflow is:

```text
Raw NYC Taxi Dataset
        |
        v
Bronze Ingestion
        |
        v
Bronze Parquet Data
        |
        v
Silver Transformation
        |
        v
Silver Parquet Data
```

## Dataset

This project uses the NYC Yellow Taxi trip dataset for January 2024.

Official source:

https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page

The raw dataset is not committed to GitHub. Download it separately and place it in the appropriate `data/raw/` directory.

## Security

- Never commit `.env` or real credentials.
- Do not commit raw or processed datasets.
- Use development credentials only on a local machine.
- Configure unique passwords and secure access before deployment.

## Future Improvements

- Implement the Gold layer.
- Add automated data-quality tests.
- Add pipeline monitoring and alerting.
- Improve logging and documentation.

## Author

NYC Yellow Taxi Data Engineering Project
