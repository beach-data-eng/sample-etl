import os
from datetime import datetime
import pandas as pd

SOURCE_URL = os.environ["SOURCE_URL"]              # เช่น https://.../iris.csv
RAW_GCS_URI = os.environ["RAW_GCS_URI"]            # เช่น gs://my-bucket/raw
RUN_DATE = os.environ.get("RUN_DATE") or datetime.utcnow().strftime("%Y-%m-%d_%H")

def main():
    print(f"RUN_DATE={RUN_DATE}")
    df = pd.read_csv(SOURCE_URL)

    out_uri = f"{RAW_GCS_URI}/{RUN_DATE}/data.csv"
    df.to_csv(out_uri, index=False)
    print(f"✅ Extract -> {out_uri}")

if __name__ == "__main__":
    main()
