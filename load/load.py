import os
from datetime import datetime
from google.cloud import bigquery

CLEAN_GCS_URI = os.environ["CLEAN_GCS_URI"]          # gs://my-bucket/clean
BQ_TABLE = os.environ["BQ_TABLE"]                    # project.dataset.table
WRITE_MODE = os.environ.get("WRITE_MODE", "APPEND")  # APPEND หรือ TRUNCATE
RUN_DATE = os.environ.get("RUN_DATE") or datetime.utcnow().strftime("%Y-%m-%d_%H")

def main():
    clean_uri = f"{CLEAN_GCS_URI}/{RUN_DATE}/data.parquet"
    client = bigquery.Client()

    job_config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.PARQUET,
        write_disposition=("WRITE_TRUNCATE" if WRITE_MODE == "TRUNCATE" else "WRITE_APPEND"),
    )

    print(f"📥 Load from: {clean_uri}")
    print(f"➡️  To table: {BQ_TABLE}")

    job = client.load_table_from_uri(clean_uri, BQ_TABLE, job_config=job_config)
    job.result()
    print("✅ Load done")

if __name__ == "__main__":
    main()
