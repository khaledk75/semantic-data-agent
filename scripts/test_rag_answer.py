import os
import sys
import yaml

from dotenv import load_dotenv

from src.llm.gemini import GeminiLLM
from src.rag.embeddings import GeminiEmbedder
from src.rag.vector_store import load_index
from src.rag.answer import answer_rag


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
    "Comment s'appelle l'intelligence artificielle "
    "dans Station 47 ?"
)

result = answer_rag(
    question,
    embedder,
    index,
    metadata,
    llm
)

print("Question :", result["question"])
print("Statut :", result["status"])
print("\nReponse :", result["answer"])

print("\nSources :")

for source in result["sources"]:

    print(
        "-",
        source["title"],
        "|",
        source["source"],
        "|",
        source["chunk_id"]
    )

if result["status"] == "ok":
    assert result["sources"]

if not sys.argv[1:]:
    assert result["status"] == "ok"
    assert any(
        name in result["answer"].lower()
        for name in ["hélios", "helios"]
    )

print("\nTEST OK")