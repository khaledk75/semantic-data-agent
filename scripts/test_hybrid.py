import os
import sys
import yaml

from dotenv import load_dotenv

from src.rag.embeddings import GeminiEmbedder
from src.rag.vector_store import load_index
from src.rag.hybrid import hybrid_search


load_dotenv(override=True)

with open("config/settings.yml") as file:
    settings = yaml.safe_load(file)

embedder = GeminiEmbedder(
    api_key=os.environ["GEMINI_API_KEY"],
    model=settings["embeddings"]["model"],
    dimensions=settings["embeddings"]["dimensions"]
)

index, metadata = load_index("artifacts/rag/")

assert embedder.model == metadata["model"]
assert embedder.dimensions == metadata["dimensions"]

question = " ".join(sys.argv[1:]) or "ORION-9"

results = hybrid_search(
    question,
    embedder,
    index,
    metadata
)

print("Question :", question)

for rank, result in enumerate(results, start=1):

    print(f"\nResultat {rank}")
    print("Titre :", result.chunk["title"])
    print("Chunk :", result.chunk["id"])
    print("Score hybride :", round(result.score, 6))
    print("Rang vectoriel :", result.vector_rank)
    print("Rang lexical :", result.lexical_rank)

expected = {
    "ORION-9": "FILM-002",
    "M-17": "SERIE-002"
}

if question in expected:
    assert results[0].chunk["document_id"] == expected[question]

print("\nTEST OK")