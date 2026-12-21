import os
import sys
import yaml

from dotenv import load_dotenv
from src.llm.gemini import GeminiLLM
from src.agent.planner import create_plan
from src.warehouse.bigquery import BigQueryWarehouse
from src.semantic.query_builder import build_query

load_dotenv(override=True)

with open("config/settings.yml") as file:
    settings = yaml.safe_load(file)

with open("semantic/sales.yml") as file:
    contract = yaml.safe_load(file)

llm = GeminiLLM(
    api_key=os.environ["GEMINI_API_KEY"],
    model=settings["llm"]["model"]
)

warehouse = BigQueryWarehouse(
    os.environ["BIGQUERY_PROJECT_ID"]
)

question = " ".join(sys.argv[1:]) or \
    "Quel est le chiffre d'affaires par categorie ?"

plan = create_plan(question, contract, llm)

print("Question :", question)
print("Plan genere :", plan)

if plan["supported"] is not True:
    raise SystemExit(plan["reason"])

sql, parameters = build_query(contract, plan, warehouse)

print("\nSQL genere :")
print(sql)

print("\nResultats :")

for row in warehouse.execute(sql, parameters):
    print(row)