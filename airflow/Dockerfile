FROM apache/airflow:2.6.3-python3.10

USER airflow
COPY requirements.txt /requirements.txt

RUN pip install --user --no-cache-dir -r /requirements.txt
