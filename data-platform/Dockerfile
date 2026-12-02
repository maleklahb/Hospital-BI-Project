FROM apache/airflow:2.10.5-python3.11
USER airflow
COPY requirements.txt /tmp/hospital-requirements.txt
RUN python -m venv /opt/airflow/bi && /opt/airflow/bi/bin/pip install --no-cache-dir -r /tmp/hospital-requirements.txt
WORKDIR /opt/airflow/project
COPY --chown=airflow:root . .
