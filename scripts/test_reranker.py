import os
import sys
import yaml

from dotenv import load_dotenv

from src.llm.gemini import GeminiLLM
from src.rag.embeddings import GeminiEmbedder
from src.rag.vector_store import load_index
from src.rag.hybrid import hybrid_search
from src.rag.reranker import rerank


load_dotenv(override=True)

with open("config/settings.yml") as file:
    settings = yaml.safe_load(file)

llm = GeminiLLM(
    api_key=os.environ["GEMINI_API_KEY"],
    model=settings["llm"]["model"]
)

embedder = GeminiEmbedder(
    api_key=os.environ["GEMINI_API_KEY"],
    model=settings["embeddings"]["model"],
    dimensions=settings["embeddings"]["dimensions"]
)

index, metadata = load_index("artifacts/rag/")

assert embedder.model == metadata["model"]
assert embedder.dimensions == metadata["dimensions"]

question = " ".join(sys.argv[1:]) or (
    "Quel film parle du programme ORION-9 ?"
)

candidates = hybrid_search(
    question,
    embedder,
    index,
    metadata,
    top_k=6
)

results = rerank(
    question,
    candidates,
    llm,
    top_k=3
)

print("Question :", question)
print("Avant reranking :", len(candidates))
print("Apres reranking :", len(results))

for result in results:

    print("\nTitre :", result.chunk["title"])
    print("Chunk :", result.chunk["id"])
    print("Pertinence :", result.relevance, "/ 3")
    print("Source :", result.chunk["source"])

if not results:
    print("Aucun document suffisamment pertinent")

assert all(result.relevance >= 2 for result in results)

if not sys.argv[1:]:
    assert results
    assert results[0].chunk["document_id"] == "FILM-002"

print("\nTEST OK")