import os
import sys
import json
import yaml

from dotenv import load_dotenv
from src.llm.gemini import GeminiLLM
from src.warehouse.bigquery import BigQueryWarehouse
from src.agent.orchestrator import run_agent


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

question = " ".join(sys.argv[1:])

result = run_agent(
    question, contract, llm, warehouse
)

print(json.dumps(
    result,
    indent=2,
    ensure_ascii=False,
    default=str
))