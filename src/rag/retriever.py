import faiss
import numpy as np

from dataclasses import dataclass

from src.rag.embeddings import Embedder


@dataclass
class SearchResult:
    chunk: dict
    score: float


def retrieve(
    question: str,
    embedder: Embedder,
    index,
    metadata: dict,
    top_k: int = 3
) -> list[SearchResult]:

    if not question.strip():
        raise ValueError("Question vide")

    if top_k <= 0:
        raise ValueError("top_k invalide")

    if index.ntotal == 0:
        return []

    query_vector = np.array(
        [embedder.embed_query(question)],
        dtype=np.float32
    )

    if query_vector.shape != (1, index.d):
        raise ValueError("Dimensions incompatibles")

    if not np.isfinite(query_vector).all():
        raise ValueError("Vecteur invalide")

    if np.linalg.norm(query_vector) == 0:
        raise ValueError("Vecteur nul")

    faiss.normalize_L2(query_vector)

    top_k = min(top_k, index.ntotal)

    scores, indices = index.search(
        query_vector,
        top_k
    )

    results = []

    for score, position in zip(
        scores[0],
        indices[0]
    ):

        if position < 0:
            continue

        results.append(
            SearchResult(
                chunk=metadata["chunks"][int(position)],
                score=float(score)
            )
        )

    return results