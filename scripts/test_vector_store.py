import numpy as np

from src.rag.vector_store import build_index
from src.rag.vector_store import load_index


index = build_index(
    "artifacts/rag/embeddings.json",
    "artifacts/rag/"
)

print("Vecteurs indexes :", index.ntotal)
print("Dimensions :", index.d)

index, metadata = load_index(
    "artifacts/rag/"
)

assert index.ntotal == 12
assert index.d == 768
assert len(metadata["chunks"]) == 12

vector = index.reconstruct(0)

assert np.isclose(
    np.linalg.norm(vector), 1.0
)

print("Index recharge :", index.ntotal)
print("Metadonnees :", len(metadata["chunks"]))
print("Premier chunk :", metadata["chunks"][0]["id"])

print("TEST OK")