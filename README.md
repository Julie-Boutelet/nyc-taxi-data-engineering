

\# NYC Yellow Taxi Data Engineering



A data engineering project using \*\*PySpark, Docker, Apache Airflow and the Medallion Architecture\*\* to process NYC Yellow Taxi trip data.



\## Architecture



The project currently implements two layers:



\- \*\*Bronze:\*\* Ingests raw NYC Yellow Taxi data and stores it in Parquet format.

\- \*\*Silver:\*\* Cleans, validates and transforms Bronze data.

\- \*\*Gold:\*\* Planned for a future iteration.



\## Technology Stack



\- Python

\- Apache Spark / PySpark

\- Apache Airflow 3.x

\- Docker \& Docker Compose

\- PostgreSQL

\- Parquet

\- JupyterLab



\## Project Structure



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



\## Prerequisites



\- Docker

\- Docker Compose

\- Git



\## Setup



Clone the repository:



```bash

git clone YOUR\_GITHUB\_REPOSITORY\_URL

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



\## Authentication \& Secrets



Each user must generate their own authentication secrets.



Generate a secure secret:



```bash

openssl rand -hex 32

```



Configure your `.env` file with your own values for:



\- `AIRFLOW\_\_API\_AUTH\_\_JWT\_SECRET`

\- `AIRFLOW\_\_API\_\_SECRET\_KEY`



Use consistent authentication settings across the relevant Airflow services. External API tokens must also be provided by each user when required.



\*\*Never commit `.env` or expose real credentials on GitHub.\*\*



\## Start Airflow



Initialize the Airflow database:



```bash

docker compose up airflow-init

```



Start the services:



```bash

docker compose up -d

```



Check container status:



```bash

docker compose ps

```



Airflow web interface:



http://localhost:8080



\### Local Development Login



\- Username: `airflow`

\- Password: `airflow`



Development credentials only. Change them before exposing Airflow to a network.



\## Start JupyterLab



```bash

docker compose --profile dev up -d jupyter

```



JupyterLab interface:



http://localhost:8888



\## Data Pipeline



```text

Raw NYC Yellow Taxi Dataset

&#x20;          |

&#x20;          v

&#x20;   Bronze Ingestion

&#x20;          |

&#x20;          v

&#x20;   Bronze Parquet

&#x20;          |

&#x20;          v

&#x20; Silver Transformation

&#x20;          |

&#x20;          v

&#x20;   Silver Parquet

&#x20;          |

&#x20;          v

&#x20;     Gold (planned)

```



\## Dataset



This project uses the \*\*NYC Yellow Taxi trip dataset for January 2024\*\*.



Official source:



https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page



The raw dataset is not included in this repository. Download it separately and place it in `data/raw/`.



\## Security



\- Never commit `.env` or real credentials.

\- Generate your own JWT secrets and API tokens.

\- Do not commit raw or processed datasets.

\- Use development credentials only locally.

\- Configure secure authentication before deployment.



\## Future Improvements



\- Implement the Gold layer.

\- Add automated data-quality tests.

\- Implement pipeline monitoring and alerting.

\- Improve logging and documentation.



\## Author



NYC Yellow Taxi Data Engineering Project



