NYC Yellow Taxi Data Engineering

A data engineering project built with PySpark, Docker, Apache Airflow and Streamlit, using the Medallion Architecture to ingest, process, transform and visualize NYC Yellow Taxi trip data.

The project demonstrates an end-to-end data engineering pipeline, from raw data ingestion to analytical dashboards.

Architecture

The project currently implements two data layers:

Bronze: Ingests raw NYC Yellow Taxi data and stores it in Parquet format.
Silver: Cleans, validates and transforms Bronze data.
Gold: Planned for a future iteration.

The processed Silver data is used by the Streamlit dashboard for revenue analysis and data visualization.

Data Pipeline
text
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

Technology Stack
Python
Apache Spark / PySpark
Apache Airflow 3.x
Docker & Docker Compose
PostgreSQL
Streamlit
Parquet
JupyterLab
Project Structure
text
nyc-taxi-data-engineering/
│
├── config/
├── dags/
├── data/
│   ├── raw/
│   ├── bronze/
│   ├── silver/
│   └── gold/
│
├── docker/
├── logs/
├── notebooks/
├── plugins/
├── src/
│   ├── ingestion/
│   ├── transformations/
│   └── analytics/
│
├── tests/
├── .env.example
├── .gitignore
├── docker-compose.yml
├── requirements.txt
└── README.md

Prerequisites

Before starting, make sure you have installed:

Docker Desktop (or Docker Engine on Linux).
Docker Compose.
Git.

For Windows users, Docker Desktop with WSL2 and Ubuntu is recommended.

1. Clone the Repository
bash
git clone YOUR_GITHUB_REPOSITORY_URL

cd nyc-taxi-data-engineering

2. Create the Required Directories

Run:

bash
mkdir -p dags logs/airflow plugins config/airflow
mkdir -p data/raw data/bronze data/silver data/gold


These directories are used by Airflow and the data processing pipeline.

3. Configure Environment Variables

Create your local environment file:

bash
cp .env.example .env


Update .env with your local project configuration, Docker group ID and authentication secrets.

Authentication & Secrets

Each user must generate their own authentication secrets.

Generate a secure secret:

bash
openssl rand -hex 32


Configure your .env file with your own values for:

text
AIRFLOW__API_AUTH__JWT_SECRET
AIRFLOW__API__SECRET_KEY


Use consistent authentication settings across the relevant Airflow services.

External API tokens must also be provided by each user when required.

Important: Never commit .env or expose real credentials on GitHub.

4. Start Airflow

Initialize the Airflow database:

bash
docker compose up airflow-init


Start the containers:

bash
docker compose up -d


Check container status:

bash
docker compose ps


Access the Airflow interface:

http://localhost:8080

Local Development Login
text
Username: airflow
Password: airflow


These are development credentials only. Change them before exposing Airflow to a network.

5. Start the Data Pipeline

Once Airflow is running:

Open the Airflow interface.
Locate the NYC Yellow Taxi DAG.
Enable the DAG if it is paused.
Trigger the DAG to start the data processing pipeline.
Monitor the task execution and logs.

The pipeline processes the raw dataset through the Bronze and Silver layers.

Expected data structure:

text
data/
├── raw/
├── bronze/
│   └── yellow_taxi/
└── silver/
    └── yellow_taxi/

6. Start the Streamlit Dashboard

The Streamlit dashboard provides a visual interface for exploring processed NYC Yellow Taxi data and revenue analytics.

Docker Volume Configuration

The Streamlit container needs access to the project's local data directory.

In docker-compose.yml, locate the Streamlit service and make sure the following volume is configured:

yaml
volumes:
  - ./data:/app/data:ro


This mounts the local data directory inside the Streamlit container.

./data: Data directory on your computer.
/app/data: Data directory inside Docker.
:ro: Read-only access to protect the original datasets.
Start Streamlit

Start all services:

bash
docker compose up -d


If you have just modified the Streamlit volume configuration, recreate its container.

First, identify the Compose service name:

bash
docker compose config --services


Then recreate the Streamlit service using its actual service name:

bash
docker compose up -d --build --force-recreate STREAMLIT_SERVICE_NAME


For example, if the service is named streamlit:

bash
docker compose up -d --build --force-recreate streamlit

Verify the Data Access

Check that the Silver dataset is available inside the Streamlit container:

bash
docker exec nyc-taxi-streamlit ls -lah /app/data/silver/yellow_taxi


If the files are displayed, the Docker volume is correctly mounted.

The expected dataset path inside the container is:

text
/app/data/silver/yellow_taxi

Access the Dashboard

Open your browser:

http://localhost:8501

The dashboard should now be available.

Important: The Silver dataset must exist before revenue analytics can be displayed. Run the data pipeline first if the dataset has not yet been generated.

7. Start JupyterLab (Optional)

To launch JupyterLab for local development and data exploration:

bash
docker compose --profile dev up -d jupyter


Access JupyterLab:

http://localhost:8888

8. Useful Docker Commands

Here are the main commands for managing the project.

Action	Command
Start all services	docker compose up -d
Stop all services	docker compose down
Check containers	docker compose ps
View all logs	docker compose logs -f
View Streamlit logs	docker logs -f nyc-taxi-streamlit
Restart Streamlit	docker restart nyc-taxi-streamlit
Restart Airflow	docker compose restart
Rebuild services	docker compose up -d --build

To check whether the Streamlit container can access the data:

bash
docker exec nyc-taxi-streamlit ls -lah /app/data/silver/

9. Troubleshooting
PATH_NOT_FOUND Error

If you encounter:

text
[PATH_NOT_FOUND] Path does not exist:
file:/app/data/silver/yellow_taxi


Check the following:

Verify that data/silver/yellow_taxi exists locally.
Check that the Streamlit service has the correct Docker volume mapping.
Make sure the container has been recreated after modifying docker-compose.yml.
Verify that the dataset is accessible inside the container.

If the error occurs in an Airflow task, remember that the Airflow service executing that task also needs access to the data directory. Configure the same volume mapping for the relevant Airflow services.

Streamlit Cannot Access the Dataset

Check the container:

bash
docker exec -it nyc-taxi-streamlit bash


Then:

bash
ls -lah /app/data/
ls -lah /app/data/silver/


If the directory is missing, verify your Docker Compose volume configuration.

Container Not Found

List the running containers:

bash
docker ps


List the Compose service names:

bash
docker compose config --services


Remember that Docker container names and Docker Compose service names are not necessarily the same.

Important: Avoid using docker compose down -v when troubleshooting. This can delete persistent Docker volumes, including database data.

Dataset

This project uses the NYC Yellow Taxi trip dataset for January 2024.

Official source:

https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page

The raw dataset is not included in this repository. Download it separately and place it in:

text
data/raw/

Security
Never commit .env or real credentials.
Generate your own JWT secrets and API tokens.
Do not commit raw or processed datasets.
Use development credentials only locally.
Configure secure authentication before deployment.
Future Improvements
Implement the Gold layer.
Add automated data-quality tests.
Implement pipeline monitoring and alerting.
Improve logging and documentation.
Expand revenue analytics and dashboard visualizations.
Author

NYC Yellow Taxi Data Engineering Project
