
# NYC Yellow Taxi Data Engineering

A data engineering project built with **Python, PySpark, Docker, Apache Airflow and Streamlit**, using the **Medallion Architecture** to ingest, process, transform and visualize NYC Yellow Taxi trip data.

This project demonstrates an end-to-end data engineering pipeline, from raw data ingestion to data transformation and revenue analytics.

## Architecture

The project currently implements two data layers:

- **Bronze Layer:** Ingests raw NYC Yellow Taxi data and stores it in Parquet format.
- **Silver Layer:** Cleans, validates and transforms Bronze data.
- **Gold Layer:** Planned for a future iteration.

The processed Silver data is used by the Streamlit dashboard for revenue analysis and data visualization.

### Data Pipeline

```text
       NYC Yellow Taxi Dataset
                  |
                  v
           Bronze Ingestion
                  |
                  v
            Bronze Parquet
                  |
                  v
         Silver Transformation
                  |
                  v
             Silver Parquet
                  |
                  v
          Streamlit Dashboard
                  |
                  v
           Revenue Analytics
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Apache Spark / PySpark | Distributed data processing |
| Apache Airflow 3.x | Workflow orchestration |
| Docker & Docker Compose | Containerization and deployment |
| PostgreSQL | Airflow metadata database |
| Streamlit | Data visualization and dashboard |
| Parquet | Columnar data storage |
| JupyterLab | Interactive development and exploration |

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

Before starting the project, make sure you have installed:

- Docker Desktop or Docker Engine.
- Docker Compose.
- Git.

For Windows users, Docker Desktop with WSL2 and Ubuntu is recommended.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd nyc-taxi-data-engineering
```

### 2. Create the Required Directories

```bash
mkdir -p dags logs/airflow plugins config/airflow
mkdir -p data/raw data/bronze data/silver data/gold
```

### 3. Configure Environment Variables

Create your local environment configuration file:

```bash
cp .env.example .env
```

Update `.env` with your local project configuration, Docker group ID and authentication secrets.

### 4. Generate Authentication Secrets

Generate a secure secret using:

```bash
openssl rand -hex 32
```

Configure your `.env` file with your own values for:

```text
AIRFLOW__API_AUTH__JWT_SECRET
AIRFLOW__API__SECRET_KEY
```

Use consistent authentication settings across the relevant Airflow services.

External API tokens must also be provided by each user when required.

**Important:** Never commit `.env` or expose real credentials on GitHub.

## Starting the Project

### 5. Initialize Airflow

Initialize the Airflow metadata database:

```bash
docker compose up airflow-init
```

Wait for the initialization process to finish successfully.

### 6. Start Docker Services

Start the project services in the background:

```bash
docker compose up -d
```

Check that the containers are running:

```bash
docker compose ps
```

### 7. Access Airflow

Once the services are running, open the Airflow web interface:

**URL:** http://localhost:8080

Local development credentials:

```text
Username: airflow
Password: airflow
```

These are development credentials only. Change them before exposing Airflow to a network.

## Data Pipeline Execution

### 8. Run the NYC Yellow Taxi DAG

Once Airflow is running:

1. Open the Airflow interface.
2. Locate the NYC Yellow Taxi DAG.
3. Enable the DAG if it is paused.
4. Trigger the DAG to start the pipeline.
5. Monitor task execution and logs.

The pipeline processes the raw dataset through the Bronze and Silver layers.

### Expected Data Structure

After successful processing, the data directory should contain:

```text
data/
├── raw/
├── bronze/
│   └── yellow_taxi/
└── silver/
    └── yellow_taxi/
```

The Silver layer contains the cleaned and transformed Yellow Taxi data used by the analytics dashboard.

## Streamlit Dashboard

The project includes a Streamlit dashboard for exploring NYC Yellow Taxi data and revenue analytics.

### 9. Configure the Docker Volume

In `docker-compose.yml`, locate the Streamlit service and make sure the following volume is configured:

```yaml
volumes:
  - ./data:/app/data:ro
```

This configuration mounts the local data directory inside the Streamlit container.

- `./data`: Data directory on your computer.
- `/app/data`: Data directory inside the container.
- `:ro`: Read-only access to protect the existing datasets.

**Important:** If Airflow also reads or processes the datasets, the relevant Airflow services must have their own data volume mapping:

```yaml
- ./data:/app/data:ro
```

### 10. Start the Streamlit Dashboard

Start the Docker services:

```bash
docker compose up -d
```

If you have just modified the Streamlit volume configuration, identify the Compose service name:

```bash
docker compose config --services
```

Recreate the Streamlit service using its actual Compose service name:

```bash
docker compose up -d --build --force-recreate STREAMLIT_SERVICE_NAME
```

Replace `STREAMLIT_SERVICE_NAME` with the actual name shown in the previous command.

### 11. Verify Data Access

Check that the Silver dataset is accessible inside the Streamlit container:

```bash
docker exec nyc-taxi-streamlit ls -lah /app/data/silver/yellow_taxi
```

The expected dataset path inside the container is:

```text
/app/data/silver/yellow_taxi
```

If the files are displayed, the Docker volume is correctly mounted.

**Note:** The Silver dataset must exist before revenue analytics can be displayed. Run the Airflow data pipeline first if the dataset has not yet been generated.

### 12. Access the Streamlit Dashboard

Open your browser:

**URL:** http://localhost:8501

The Streamlit dashboard provides a visual interface for exploring processed NYC Yellow Taxi data and revenue analytics.

## JupyterLab (Optional)

### 13. Start JupyterLab

JupyterLab can be launched for interactive development, data exploration and testing.

Start the JupyterLab service:

```bash
docker compose --profile dev up -d jupyter
```

Access JupyterLab:

**URL:** http://localhost:8888

## Useful Docker Commands

### Container Management

| Action | Command |
|---|---|
| Start all services | `docker compose up -d` |
| Stop all services | `docker compose down` |
| Check container status | `docker compose ps` |
| View all logs | `docker compose logs -f` |
| Restart services | `docker compose restart` |
| Rebuild services | `docker compose up -d --build` |
| List Compose services | `docker compose config --services` |

### Streamlit Commands

| Action | Command |
|---|---|
| View Streamlit logs | `docker logs -f nyc-taxi-streamlit` |
| Restart Streamlit | `docker restart nyc-taxi-streamlit` |
| Check Silver data | `docker exec nyc-taxi-streamlit ls -lah /app/data/silver/` |

## Troubleshooting

### PATH_NOT_FOUND Error

If you encounter the following error:

```text
[PATH_NOT_FOUND] Path does not exist:
file:/app/data/silver/yellow_taxi
```

This means the application cannot find the expected Silver dataset inside the container.

Check the following:

1. Verify that `data/silver/yellow_taxi` exists locally.
2. Check that the Streamlit service has the correct Docker volume mapping.
3. Recreate the Streamlit container after modifying `docker-compose.yml`.
4. Verify that the dataset is accessible inside the container.

If the error occurs in an Airflow task, make sure the relevant Airflow services also have access to the data directory.

Add this volume to the relevant Airflow service configurations:

```yaml
- ./data:/app/data:ro
```

### Streamlit Cannot Access the Dataset

Enter the Streamlit container:

```bash
docker exec -it nyc-taxi-streamlit bash
```

Check the data directories:

```bash
ls -lah /app/data/
ls -lah /app/data/silver/
```

If the directories are missing, verify your Docker Compose volume configuration.

### Container Not Found

List the running Docker containers:

```bash
docker ps
```

List the Docker Compose service names:

```bash
docker compose config --services
```

Remember that Docker container names and Docker Compose service names are not necessarily the same.

**Important:** Avoid using `docker compose down -v` when troubleshooting. This can delete persistent Docker volumes, including database data.

## Dataset

This project uses the **NYC Yellow Taxi trip dataset for January 2024**.

The official dataset is available from the NYC Taxi & Limousine Commission:

[NYC Taxi & Limousine Commission – Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)

The raw dataset is not included in this repository. Download it separately and place it in:

```text
data/raw/
```

## Security

- Never commit `.env` or real credentials.
- Generate your own JWT secrets and API tokens.
- Do not commit raw or processed datasets.
- Use development credentials only locally.
- Configure secure authentication before deployment.

## Future Improvements

Planned improvements include:

- Implementing the Gold layer.
- Adding automated data-quality tests.
- Implementing pipeline monitoring and alerting.
- Improving logging and documentation.
- Expanding revenue analytics and dashboard visualizations.

## Author

**NYC Yellow Taxi Data Engineering Project**
