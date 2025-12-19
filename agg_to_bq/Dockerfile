FROM python:3.11-slim

WORKDIR /app

RUN pip install --no-cache-dir \
    pandas \
    google-cloud-storage \
    google-cloud-bigquery

COPY job_agg_to_bq.py .

CMD ["python", "job_agg_to_bq.py"]
