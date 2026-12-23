import os
import yaml

from pathlib import Path
from dotenv import load_dotenv

from src.llm.gemini import GeminiLLM
from src.warehouse.bigquery import BigQueryWarehouse
from src.rag.embeddings import GeminiEmbedder
from src.rag.service import DocumentSearch
from src.agent.responder import answer_question


ROOT = Path(__file__).resolve().parents[2]


def ask_agent(question: str) -> dict:

    load_dotenv(ROOT / ".env", override=True)

    with open(ROOT / "config/settings.yml") as file:
        settings = yaml.safe_load(file)

    with open(ROOT / "semantic/sales.yml") as file:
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
        ROOT / "artifacts/rag/"
    )

    return answer_question(
        question,
        contract,
        llm,
        warehouse,
        document_search
    )