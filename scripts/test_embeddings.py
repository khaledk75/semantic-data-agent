import os
import json
import yaml

from pathlib import Path
from dataclasses import asdict
from dotenv import load_dotenv

from src.rag.loader import load_documents
from src.rag.chunker import chunk_documents
from src.rag.embeddings import GeminiEmbedder


load_dotenv(override=True)

with open("config/settings.yml") as file:
    settings = yaml.safe_load(file)

embedder = GeminiEmbedder(
    api_key=os.environ["GEMINI_API_KEY"],
    model=settings["embeddings"]["model"],
    dimensions=settings["embeddings"]["dimensions"]
)

documents = load_documents(
    "data/documents/catalog.json"
)

chunks = chunk_documents(documents)

texts = [
    f"{chunk.title}\n{chunk.text}"
    for chunk in chunks
]

vectors = embedder.embed_documents(texts)

assert len(vectors) == len(chunks)
assert all(len(vector) == 768 for vector in vectors)

print("Chunks :", len(chunks))
print("Vecteurs :", len(vectors))
print("Dimensions :", len(vectors[0]))
print("Exemple :", vectors[0][:5])

query_vector = embedder.embed_query(
    "Quel film parle d'intelligence artificielle ?"
)

assert len(query_vector) == 768

print("Dimensions de la question :", len(query_vector))

output = Path("artifacts/rag/embeddings.json")

output.parent.mkdir(
    parents=True,
    exist_ok=True
)

payload = {
    "model": embedder.model,
    "dimensions": embedder.dimensions,
    "records": [
        {
            "chunk": asdict(chunk),
            "vector": vector
        }
        for chunk, vector in zip(chunks, vectors)
    ]
}

with open(output, "w", encoding="utf-8") as file:
    json.dump(payload, file, ensure_ascii=False)

print("Embeddings sauvegardes :", output)
print("TEST OK")