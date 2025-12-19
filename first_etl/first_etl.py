from google.cloud import storage
# import pandas as pd
import pyarrow.parquet as pq
import datetime
import os
import tempfile

PROJECT_ID = "stoked-summer-481406-b8"
BUCKET = "beach-gcp-bucket"
BLOB_IN = "yellow_trip/raw/yellow_tripdata_2025-10.parquet"

# ถ้ารู้คอลัมน์ที่ต้องใช้ ให้ใส่ list เพื่อลด RAM/เวลา (แก้ชื่อคอลัมน์ตามไฟล์จริง)
COLUMNS = ["VendorID","tpep_pickup_datetime", "passenger_count", "trip_distance"]

SAMPLE_N = 1000


def main():
    client = storage.Client(project=PROJECT_ID)
    bucket = client.bucket(BUCKET, user_project=PROJECT_ID)

    # 1) ดาวน์โหลด parquet ลงไฟล์ชั่วคราวใน /tmp (ไม่โหลดทั้งก้อนเข้า RAM)
    with tempfile.NamedTemporaryFile(suffix=".parquet", delete=False) as f:
        local_parquet_path = f.name

    try:
        bucket.blob(BLOB_IN).download_to_filename(local_parquet_path)

        # 2) อ่าน parquet ด้วย pyarrow (เลือก column ได้)
        table = pq.read_table(local_parquet_path, columns=COLUMNS)

        # 3) แปลงเป็น pandas แล้วค่อย sample
        df = table.to_pandas()
        df_sample = df.sample(min(SAMPLE_N, len(df)), random_state=42)

        # 4) เขียนออก GCS
        time_output = datetime.datetime.now().strftime("%Y_%m_%d_%H_%M")
        blob_out = f"yellow_trip/data_minutely/data_output_{time_output}.csv"

        csv_path = os.path.join("/tmp", f"data_output_{time_output}.csv")
        df_sample.to_csv(csv_path, index=False)

        bucket.blob(blob_out).upload_from_filename(csv_path, content_type="text/csv")

        print(f"OK: wrote gs://{BUCKET}/{blob_out}")
        return "OK"

    finally:
        # cleanup tmp file
        try:
            os.remove(local_parquet_path)
        except OSError:
            pass


if __name__ == "__main__":
    main()

