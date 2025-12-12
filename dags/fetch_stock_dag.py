from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import os
import yfinance as yf
import psycopg2
from psycopg2.extras import execute_values

DEFAULT_ARGS = {
    'owner': 'airflow',
    'depends_on_past': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

def fetch_and_store(**context):
    tickers = os.environ.get('TICKERS', 'AAPL,MSFT,GOOGL').split(',')
    db_user = os.environ.get('POSTGRES_USER', 'airflow')
    db_password = os.environ.get('POSTGRES_PASSWORD', 'airflow')
    db_name = os.environ.get('POSTGRES_DB', 'airflow')
    db_host = os.environ.get('POSTGRES_HOST', 'postgres')
    db_port = os.environ.get('POSTGRES_PORT', '5432')

    conn = None
    try:
        conn = psycopg2.connect(host=db_host, port=db_port, dbname=db_name, user=db_user, password=db_password)
        cur = conn.cursor()
        cur.execute("""
        CREATE TABLE IF NOT EXISTS stock_prices (
            id SERIAL PRIMARY KEY,
            ticker TEXT NOT NULL,
            fetched_at TIMESTAMP NOT NULL,
            open NUMERIC,
            high NUMERIC,
            low NUMERIC,
            close NUMERIC,
            volume BIGINT
        );""")
        conn.commit()

        rows = []
        now = datetime.utcnow()
        for t in tickers:
            t = t.strip().upper()
            try:
                data = yf.Ticker(t).history(period='1d')
                if data.empty:
                    # handle missing data gracefully
                    continue
                latest = data.iloc[-1]
                rows.append((t, now, float(latest.get('Open', None) or 0), float(latest.get('High', None) or 0),
                             float(latest.get('Low', None) or 0), float(latest.get('Close', None) or 0),
                             int(latest.get('Volume', 0) or 0)))
            except Exception as e:
                # log and continue on errors for individual tickers
                print(f"Error fetching {t}: {e}")

        if rows:
            insert_query = "INSERT INTO stock_prices (ticker, fetched_at, open, high, low, close, volume) VALUES %s"
            execute_values(cur, insert_query, rows)
            conn.commit()
    except Exception as e:
        print('Database error or connection issue:', e)
        if conn:
            conn.rollback()
    finally:
        if conn:
            conn.close()

with DAG(
    dag_id='fetch_stock_data',
    default_args=DEFAULT_ARGS,
    description='Fetch stock data from Yahoo Finance and store in Postgres',
    schedule_interval='@hourly',
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=['stocks'],
) as dag:
    fetch_task = PythonOperator(
        task_id='fetch_and_store',
        python_callable=fetch_and_store,
        provide_context=True
    )