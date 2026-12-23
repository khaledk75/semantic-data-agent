import os
import sys
import yaml

from dotenv import load_dotenv

from src.rag.embeddings import GeminiEmbedder
from src.rag.vector_store import load_index
from src.rag.retriever import retrieve


load_dotenv(override=True)

with open("config/settings.yml") as file:
    settings = yaml.safe_load(file)

embedder = GeminiEmbedder(
    api_key=os.environ["GEMINI_API_KEY"],
    model=settings["embeddings"]["model"],
    dimensions=settings["embeddings"]["dimensions"]
)

index, metadata = load_index(
    "artifacts/rag/"
)

assert embedder.model == metadata["model"]
assert embedder.dimensions == metadata["dimensions"]

question = " ".join(sys.argv[1:]) or (
    "Quel film parle d'une intelligence artificielle "
    "dans une station spatiale ?"
)

results = retrieve(
    question,
    embedder,
    index,
    metadata,
    top_k=3
)

print("Question :", question)

for rank, result in enumerate(results, start=1):

    print(f"\nResultat {rank}")
    print("Titre :", result.chunk["title"])
    print("Chunk :", result.chunk["id"])
    print("Score :", round(result.score, 4))
    print("Source :", result.chunk["source"])
    print("Texte :", result.chunk["text"])

assert len(results) == 3

assert results[0].score >= results[1].score
assert results[1].score >= results[2].score

if not sys.argv[1:]:
    assert results[0].chunk["document_id"] == "FILM-001"

print("\nTEST OK")