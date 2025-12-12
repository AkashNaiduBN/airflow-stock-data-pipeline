set -e
export AIRFLOW__CORE__SQL_ALCHEMY_CONN="postgresql+psycopg2://${POSTGRES_USER}:${POSTGRES_PASSWORD}@postgres:5432/${POSTGRES_DB}"
airflow db upgrade
airflow users test || true
airflow users create --username admin --firstname Admin --lastname User --role Admin --email admin@example.com --password admin || true
mkdir -p /opt/airflow/logs
airflow webserver &
airflow scheduler