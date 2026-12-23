from dataclasses import dataclass

from src.rag.loader import Document

@dataclass(frozen=True)
class Chunk:
    id: str
    document_id: str
    title: str
    text: str
    source: str
    metadata: dict
    start_word: int
    end_word: int

def chunk_documents(
    documents: list[Document],
    chunk_size: int = 45,
    overlap: int = 10
) -> list[Chunk]:

    if chunk_size <= 0 or not 0 <= overlap < chunk_size:
        raise ValueError("Configuration de chunking invalide")

    chunks = []

    for doc in documents:

        words = doc.text.split()
        step = chunk_size - overlap
        chunk_number = 1

        for start in range(0, len(words), step):

            end = min(start + chunk_size, len(words))

            chunk = Chunk(
                id=f"{doc.id}_{chunk_number:03d}",
                document_id=doc.id,
                title=doc.title,
                text=" ".join(words[start:end]),
                source=doc.source,
                metadata=doc.metadata.copy(),
                start_word=start,
                end_word=end
            )

            chunks.append(chunk)

            chunk_number += 1

            if end == len(words):
                break

    return chunks