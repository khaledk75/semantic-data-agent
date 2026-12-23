import re
import math
import unicodedata

from collections import Counter
from dataclasses import dataclass

from src.rag.retriever import retrieve, SearchResult


@dataclass
class HybridResult:
    chunk: dict
    score: float
    vector_rank: int | None
    lexical_rank: int | None


def tokenize(text: str) -> list[str]:

    text = unicodedata.normalize(
        "NFKD", text.lower()
    )

    text = "".join(
        char for char in text
        if not unicodedata.combining(char)
    )

    return re.findall(
        r"[a-z0-9]+(?:-[a-z0-9]+)*",
        text
    )


def bm25_search(
    question: str,
    chunks: list[dict],
    top_k: int = 6
) -> list[SearchResult]:

    if not chunks:
        return []

    query_terms = set(tokenize(question))

    corpus = [
        tokenize(
            f"{chunk['title']} {chunk['text']}"
        )
        for chunk in chunks
    ]

    document_count = len(corpus)

    avg_length = sum(
        len(tokens) for tokens in corpus
    ) / document_count

    if avg_length == 0:
        return []

    doc_frequency = Counter()

    for tokens in corpus:
        doc_frequency.update(set(tokens))

    k1 = 1.5
    b = 0.75
    results = []

    for chunk, tokens in zip(chunks, corpus):

        frequencies = Counter(tokens)
        score = 0.0

        for term in query_terms:

            frequency = frequencies[term]

            if frequency == 0:
                continue

            df = doc_frequency[term]

            idf = math.log(
                1 + (document_count - df + 0.5)
                / (df + 0.5)
            )

            score += idf * (
                frequency * (k1 + 1)
            ) / (
                frequency + k1 * (
                    1 - b + b * len(tokens) / avg_length
                )
            )

        if score > 0:
            results.append(
                SearchResult(chunk, score)
            )

    return sorted(
        results,
        key=lambda result: result.score,
        reverse=True
    )[:top_k]


def hybrid_search(
    question,
    embedder,
    index,
    metadata,
    top_k=3,
    candidate_k=6
) -> list[HybridResult]:

    vector_results = retrieve(
        question,
        embedder,
        index,
        metadata,
        top_k=candidate_k
    )

    lexical_results = bm25_search(
        question,
        metadata["chunks"],
        top_k=candidate_k
    )

    combined = {}

    for method, results in [
        ("vector", vector_results),
        ("lexical", lexical_results)
    ]:

        for rank, result in enumerate(results, start=1):

            chunk_id = result.chunk["id"]

            if chunk_id not in combined:

                combined[chunk_id] = HybridResult(
                    chunk=result.chunk,
                    score=0.0,
                    vector_rank=None,
                    lexical_rank=None
                )

            entry = combined[chunk_id]

            entry.score += 1 / (60 + rank)

            if method == "vector":
                entry.vector_rank = rank
            else:
                entry.lexical_rank = rank

    return sorted(
        combined.values(),
        key=lambda result: result.score,
        reverse=True
    )[:top_k]