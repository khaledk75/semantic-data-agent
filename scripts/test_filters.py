import os
import yaml

from decimal import Decimal
from dotenv import load_dotenv
from src.warehouse.bigquery import BigQueryWarehouse
from src.semantic.query_builder import build_query

load_dotenv(override=True)

warehouse = BigQueryWarehouse(
    os.environ["BIGQUERY_PROJECT_ID"]
)

with open("semantic/sales.yml") as file:
    contract = yaml.safe_load(file)

plan = {
    "metrics": ["total_revenue"],
    "dimensions": [],
    "filters": [
        {
            "dimension": "city",
            "operator": "eq",
            "value": "Paris"
        },
        {
            "dimension": "order_month",
            "operator": "eq",
            "value": "2026-11-01"
        }
    ]
}

sql, parameters = build_query(contract, plan, warehouse)

print("SQL :", sql)
print("Parametres :", parameters)

rows = warehouse.execute(sql, parameters)

print("Resultats :", rows)

assert rows[0]["total_revenue"] == Decimal("619.70")

print("TEST OK")