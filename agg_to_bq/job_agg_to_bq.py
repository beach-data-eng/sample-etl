import os
import io
import pandas as pd
from google.cloud import storage, bigquery

PROJECT_ID = os.getenv("PROJECT_ID", "")
BQ_DATASET = os.getenv("BQ_DATASET", "beach_etl")
BQ_TABLE = os.getenv("BQ_TABLE", "yellow_trip_agg_minutely")

BUCKET = os.getenv("BUCKET", "")
OBJECT = os.getenv("OBJECT", "")  # เช่น yellow_trip/data_minutely/data_output_xxx.csv

def main():
    if not BUCKET or not OBJECT:
        raise ValueError("Missing BUCKET or OBJECT env var")

    # อ่าน CSV จาก GCS
    gcs = storage.Client(project=PROJECT_ID or None)
    data = gcs.bucket(BUCKET).blob(OBJECT).download_as_bytes()
    df = pd.read_csv(io.BytesIO(data))

    # แปลง datetime → date
    df["tpep_pickup_datetime"] = pd.to_datetime(
        df["tpep_pickup_datetime"], errors="coerce"
    )
    df["pickup_date"] = df["tpep_pickup_datetime"].dt.date

    # Agg
    agg = (
        df.groupby(["VendorID", "pickup_date"], as_index=False)
          .agg(
              passenger_count_sum=("passenger_count", "sum"),
              trip_distance_sum=("trip_distance", "sum"),
          )
    )

    # Load เข้า BigQuery (append)
    bq = bigquery.Client(project=PROJECT_ID or None)
    table_id = f"{bq.project}.{BQ_DATASET}.{BQ_TABLE}"

    job = bq.load_table_from_dataframe(
        agg,
        table_id,
        job_config=bigquery.LoadJobConfig(
            write_disposition="WRITE_APPEND"
        ),
    )
    job.result()

    print(f"OK: loaded {len(agg)} rows into {table_id}")

if __name__ == "__main__":
    main()
