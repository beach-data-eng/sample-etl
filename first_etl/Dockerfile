FROM python:3.11-slim

WORKDIR /app

RUN pip install --no-cache-dir \
    pandas \
    pyarrow \
    google-cloud-storage

COPY first_etl.py .

CMD ["python", "first_etl.py"]
