import os
import yaml

from dotenv import load_dotenv
from src.warehouse.bigquery import BigQueryWarehouse
from src.semantic.query_builder import build_sql

load_dotenv(override=True)

warehouse = BigQueryWarehouse(
    os.environ["BIGQUERY_PROJECT_ID"]
)

with open("semantic/sales.yml") as file:
    contract = yaml.safe_load(file)

plan = {
    "metrics": ["total_revenue"],
    "dimensions": ["category"],
    "order_by": "total_revenue",
    "direction": "DESC"
}

sql = build_sql(contract, plan, warehouse)

print("SQL genere :")
print(sql)

print("\nResultats :")

for row in warehouse.execute(sql):
    print(row)