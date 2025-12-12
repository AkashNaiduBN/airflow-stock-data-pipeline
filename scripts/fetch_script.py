# This script is provided for local testing outside of Airflow if needed.
import os
import yfinance as yf
from datetime import datetime
import psycopg2
from psycopg2.extras import execute_values

def fetch_once():
    tickers = os.environ.get('TICKERS', 'AAPL,MSFT,GOOGL').split(',')
    db_user = os.environ.get('POSTGRES_USER', 'airflow')
    db_password = os.environ.get('POSTGRES_PASSWORD', 'airflow')
    db_name = os.environ.get('POSTGRES_DB', 'airflow')
    db_host = os.environ.get('POSTGRES_HOST', 'localhost')
    db_port = os.environ.get('POSTGRES_PORT', '5432')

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
        data = yf.Ticker(t).history(period='1d')
        if data.empty:
            continue
        latest = data.iloc[-1]
        rows.append((t, now, float(latest.get('Open', None) or 0), float(latest.get('High', None) or 0),
                     float(latest.get('Low', None) or 0), float(latest.get('Close', None) or 0),
                     int(latest.get('Volume', 0) or 0)))
    if rows:
        insert_query = "INSERT INTO stock_prices (ticker, fetched_at, open, high, low, close, volume) VALUES %s"
        execute_values(cur, insert_query, rows)
        conn.commit()
    conn.close()

if __name__ == '__main__':
    fetch_once()