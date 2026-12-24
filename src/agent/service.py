import os
import yaml
import time

from pathlib import Path
from dotenv import load_dotenv

from src.llm.gemini import GeminiLLM
from src.warehouse.bigquery import BigQueryWarehouse
from src.rag.embeddings import GeminiEmbedder
from src.rag.service import DocumentSearch
from src.agent.responder import answer_question
from src.agent.telemetry import record_request
from src.agent.usage import UsageTracker


ROOT = Path(__file__).resolve().parents[2]


def _ask_agent(question: str, usage: UsageTracker) -> dict:

    load_dotenv(ROOT / ".env", override=True)

    with open(ROOT / "config/settings.yml") as file:
        settings = yaml.safe_load(file)

    with open(ROOT / "semantic/sales.yml") as file:
        contract = yaml.safe_load(file)

    api_key = os.environ["GEMINI_API_KEY"]

    llm = GeminiLLM(
        api_key=api_key,
        usage=usage,
        model=settings["llm"]["model"]
    )

    warehouse = BigQueryWarehouse(
        os.environ["BIGQUERY_PROJECT_ID"]
    )

    embedder = GeminiEmbedder(
        api_key=api_key,
        usage=usage,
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
def ask_agent(question: str) -> dict:

    start = time.perf_counter()
    usage = UsageTracker()

    try:

        result = _ask_agent(question, usage)

    except Exception as error:

        code = getattr(error, "code", None)

        record_request(
            tool=None,
            status="error",
            duration=time.perf_counter() - start,
            error_type=type(error).__name__,
            usage=usage.to_dict(),
            error_code=code if isinstance(code, int) else None
        )

        raise

    record_request(
        tool=result.get("tool"),
        status=result.get("status"),
        usage=usage.to_dict(),
        duration=time.perf_counter() - start
    )

    return result