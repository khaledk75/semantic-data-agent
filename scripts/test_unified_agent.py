import os
import sys
import json
import yaml

from dotenv import load_dotenv

from src.llm.gemini import GeminiLLM
from src.warehouse.bigquery import BigQueryWarehouse
from src.rag.embeddings import GeminiEmbedder
from src.rag.service import DocumentSearch
from src.agent.responder import answer_question


load_dotenv(override=True)

with open("config/settings.yml") as file:
    settings = yaml.safe_load(file)

with open("semantic/sales.yml") as file:
    contract = yaml.safe_load(file)

api_key = os.environ["GEMINI_API_KEY"]

llm = GeminiLLM(
    api_key=api_key,
    model=settings["llm"]["model"]
)

warehouse = BigQueryWarehouse(
    os.environ["BIGQUERY_PROJECT_ID"]
)

embedder = GeminiEmbedder(
    api_key=api_key,
    model=settings["embeddings"]["model"],
    dimensions=settings["embeddings"]["dimensions"]
)

document_search = DocumentSearch(
    embedder,
    llm,
    "artifacts/rag/"
)

question = " ".join(sys.argv[1:])

result = answer_question(
    question,
    contract,
    llm,
    warehouse,
    document_search
)

print(json.dumps(
    result,
    indent=2,
    ensure_ascii=False,
    default=str
))