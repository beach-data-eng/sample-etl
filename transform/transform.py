import os
from datetime import datetime
import pandas as pd

RAW_GCS_URI = os.environ["RAW_GCS_URI"]              # gs://my-bucket/raw
CLEAN_GCS_URI = os.environ["CLEAN_GCS_URI"]          # gs://my-bucket/clean
RUN_DATE = os.environ.get("RUN_DATE") or datetime.utcnow().strftime("%Y-%m-%d_%H")

def main():
    raw_uri = f"{RAW_GCS_URI}/{RUN_DATE}/data.csv"
    clean_uri = f"{CLEAN_GCS_URI}/{RUN_DATE}/data.parquet"

    print(f"📥 Read: {raw_uri}")
    df = pd.read_csv(raw_uri, storage_options={"token": "google_default"})

    # transform ง่ายๆ
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    df = df.drop_duplicates()

    print(f"📤 Write: {clean_uri}")
    df.to_parquet(clean_uri, index=False, storage_options={"token": "google_default"})
    print("✅ Transform done")

if __name__ == "__main__":
    main()
