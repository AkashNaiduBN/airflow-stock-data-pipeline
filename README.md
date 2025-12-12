# Dockerized Airflow Stock Data Pipeline

This repository implements a Dockerized data pipeline using Apache Airflow that fetches stock data from Yahoo Finance and stores it in a PostgreSQL database. The pipeline is scheduled hourly and includes error handling for missing data and API errors.

## What is included
- `docker-compose.yml` - Compose file describing PostgreSQL and Airflow services.
- `airflow/Dockerfile` - Custom Airflow image that installs Python dependencies.
- `airflow/requirements.txt` - Python packages required by the DAG and scripts.
- `dags/fetch_stock_dag.py` - Airflow DAG that fetches stock data and writes to Postgres.
- `scripts/start-airflow.sh` - Entrypoint script to initialize DB and start Airflow.
- `scripts/fetch_script.py` - Helper script to test fetching outside of Airflow.
- `logs/` - Directory used by Airflow for logs.

## Prerequisites
- Docker and Docker Compose installed on your machine.
- Internet access to pull Docker images and fetch data from Yahoo Finance.
- At least 4 GB free disk space for images and containers.

## Environment variables
You can set environment variables in your shell or supply a `.env` file in the repository root.
- `POSTGRES_USER` (default: `airflow`)
- `POSTGRES_PASSWORD` (default: `airflow`)
- `POSTGRES_DB` (default: `airflow`)
- `TICKERS` (default: `AAPL,MSFT,GOOGL`)

## Build and run (commands to run in your terminal)
1. Build and start services:
   ```bash
   docker compose build
   docker compose up -d
   ```

2. Initialize the database and create the Airflow admin user (if not already created):
   ```bash
   docker compose exec airflow /bin/bash -c "airflow db upgrade && airflow users create --username admin --firstname Admin --lastname User --role Admin --email admin@example.com --password admin || true"
   ```

3. Verify Airflow is running and list DAGs:
   ```bash
   docker compose ps
   docker compose exec airflow airflow dags list
   ```

4. Trigger the DAG manually (optional):
   ```bash
   docker compose exec airflow airflow dags trigger fetch_stock_data
   ```

5. To view logs (optional):
   ```bash
   docker compose logs -f
   ```

## Troubleshooting
- If the Airflow webserver does not appear on http://localhost:8080, check container logs:
  ```bash
  docker compose logs airflow
  ```
- If package installation fails during image build, ensure you have internet access and that the base image tag matches an available Airflow image.

## Structure
- `dags/` - Airflow DAG files
- `airflow/` - Dockerfile and Python requirements
- `scripts/` - Entrypoint and helper scripts