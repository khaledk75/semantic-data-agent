import os
from pathlib import Path

from dotenv import load_dotenv
from google.cloud import bigquery

ROOT = Path(__file__).resolve().parents[2]

load_dotenv(ROOT / ".env", override=True)

PROJECT_ID = os.environ["BIGQUERY_PROJECT_ID"]
DATASET = "sda_raw"
LOCATION = "EU"

client = bigquery.Client(
    project=PROJECT_ID,
    location=LOCATION
)

dataset = bigquery.Dataset(f"{PROJECT_ID}.{DATASET}")
dataset.location = LOCATION

client.create_dataset(dataset, exists_ok=True)

SCHEMAS = {
    "customers": [
        ("customer_id", "STRING"),
        ("customer_name", "STRING"),
        ("city", "STRING")
    ],
    "products": [
        ("product_id", "STRING"),
        ("product_name", "STRING"),
        ("category", "STRING")
    ],
    "orders": [
        ("order_line_id", "STRING"),
        ("order_id", "STRING"),
        ("order_date", "DATE"),
        ("customer_id", "STRING"),
        ("product_id", "STRING"),
        ("quantity", "INTEGER"),
        ("unit_price", "NUMERIC"),
        ("status", "STRING")
    ]
}

for table_name, fields in SCHEMAS.items():

    table_id = f"{PROJECT_ID}.{DATASET}.{table_name}"

    job_config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.CSV,
        skip_leading_rows=1,
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
        schema=[
            bigquery.SchemaField(name, field_type)
            for name, field_type in fields
        ]
    )

    with open(ROOT / "data" / f"{table_name}.csv", "rb") as file:
        job = client.load_table_from_file(
            file,
            table_id,
            job_config=job_config
        )

    job.result()

    table = client.get_table(table_id)

    print(f"{table_name}: {table.num_rows} lignes chargees")