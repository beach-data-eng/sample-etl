import io
import datetime
import pandas as pd
from google.cloud import storage

PROJECT_ID = "stoked-summer-481406-b8"
BUCKET = "beach-gcp-bucket"
BLOB_IN = "yellow_trip/raw/yellow_tripdata_2025-10.parquet"
BLOB_OUT_PREFIX = "yellow_trip/data_minutely"

def main():
    client = storage.Client(project=PROJECT_ID)
    bucket = client.bucket(BUCKET)

    # อ่าน parquet จาก GCS
    data = bucket.blob(BLOB_IN).download_as_bytes()
    df = pd.read_parquet(io.BytesIO(data))

    # ตัวอย่าง: สุ่ม 1000 แถว
    df_sample = df.sample(1000)

    # ตั้งชื่อไฟล์ตามเวลา (ถึงนาที)
    ts = datetime.datetime.now().strftime("%Y_%m_%d_%H_%M")
    blob_out = f"{BLOB_OUT_PREFIX}/data_output_{ts}.csv"

    buf = io.StringIO()
    df_sample.to_csv(buf, index=False)

    bucket.blob(blob_out).upload_from_string(
        buf.getvalue(), content_type="text/csv"
    )

    print(f"OK: uploaded gs://{BUCKET}/{blob_out}")

if __name__ == "__main__":
    main()
