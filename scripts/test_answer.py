import os
import sys
import yaml

from dotenv import load_dotenv
from src.llm.gemini import GeminiLLM
from src.warehouse.bigquery import BigQueryWarehouse
from src.agent.responder import answer_question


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

result = answer_question(
    question, contract, llm, warehouse
)

print("Question :", question)
print("Outil :", result["tool"])
print("Donnees :", result["data"])
print("\nReponse :")
print(result["answer"])