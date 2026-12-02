# NYC Taxi Data Engineering Project 🚕 

## Project Overview

This project focuses on building an end-to-end data engineering pipeline using the NYC Yellow Taxi dataset.

The objective is to ingest, process, clean, validate, and transform taxi trip data into structured datasets ready for analytics.

The project follows the **Medallion Architecture**, with three main layers:

- **Bronze:** Raw ingested data stored in Parquet format.
- **Silver:** Cleaned and validated data, with data quality checks.
- **Gold:** Aggregated datasets designed for analytical queries and reporting.

## Technologies Used

- Python
- Apache Spark (PySpark)
- Docker & Docker Compose
- JupyterLab
- Git & GitHub
- Parquet

## Project Architecture

```text
nyc-taxi-data-engineering/
│
├── config/
├── data/
│   ├── raw/
│   ├── bronze/
│   ├── silver/
│   └── gold/
│
├── docker/
│   └── Dockerfile
│
├── notebooks/
│   └── data_quality_analysis.ipynb
│
├── src/
│   ├── ingestion/
│   ├── transformations/
│   └── analytics/
│
├── tests/
├── logs/
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Data Source

The project uses the NYC Yellow Taxi trip records.

The dataset currently used includes:
- January 2024 Yellow Taxi trip data.
- Taxi Zone Lookup reference data.

Source: [NYC Taxi & Limousine Commission – Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)

## Pipeline Implementation

### 1. Bronze Layer – Data Ingestion

- Ingest Yellow Taxi trip data.
- Store data in Parquet format.
- Preserve the original ingested data for further processing.

### 2. Silver Layer – Data Quality & Transformation

Data quality analysis includes:

- Missing value detection.
- Duplicate detection.
- Timestamp validation.
- Trip duration validation.
- Distance and fare analysis.
- Anomaly detection.
- Data quality flags.

### 3. Gold Layer – Analytics

Planned analytical datasets include:

- Trip volume by day.
- Revenue analysis.
- Popular pickup and drop-off locations.
- Average trip duration and distance.
- Payment type distribution.

## Getting Started

### Prerequisites

- Docker Desktop
- Git
- A local copy of the required NYC Taxi dataset files

### 1. Clone the repository

```bash
git clone https://github.com/Julie-Boutelet/nyc-taxi-data-engineering.git

cd nyc-taxi-data-engineering
```

### 2. Start the Docker environment

```bash
docker compose up -d --build
```

### 3. Access JupyterLab

Open your browser:

```text
http://localhost:8888
```

### 4. Stop the environment

```bash
docker compose down
```

## Current Project Status

- [x] Docker environment setup
- [x] PySpark environment setup
- [x] Yellow Taxi data ingestion
- [x] Bronze layer creation
- [x] Initial data profiling
- [x] Missing value analysis
- [x] Timestamp anomaly investigation
- [ ] Complete Silver layer transformations
- [ ] Implement automated data quality checks
- [ ] Build Gold analytical datasets
- [ ] Add automated tests

## Project Goals

The main goals of this project are to:

- Develop practical data engineering skills.
- Build a reproducible data processing environment.
- Apply data quality and validation techniques.
- Implement a scalable data pipeline using PySpark.
- Prepare structured data for downstream analytics.

---

**Author:** Julie Boutelet

**GitHub:** [NYC Taxi Data Engineering](https://github.com/Julie-Boutelet/nyc-taxi-data-engineering)

