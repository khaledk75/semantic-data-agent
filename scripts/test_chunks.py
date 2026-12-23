from src.rag.loader import load_documents
from src.rag.chunker import chunk_documents

documents = load_documents(
    "data/documents/catalog.json"
)

chunks = chunk_documents(
    documents,
    chunk_size=45,
    overlap=10
)

for chunk in chunks:

    print("\nChunk :", chunk.id)
    print("Source :", chunk.source)
    print("Metadonnees :", chunk.metadata)
    print("Nombre de mots :", len(chunk.text.split()))
    print("Texte :", chunk.text)

assert len(chunks) > len(documents)
assert len({chunk.id for chunk in chunks}) == len(chunks)

for chunk in chunks:
    assert len(chunk.text.split()) <= 45

for doc in documents:

    doc_chunks = [
        chunk for chunk in chunks
        if chunk.document_id == doc.id
    ]

    assert doc_chunks[0].start_word == 0

    assert doc_chunks[-1].end_word == len(doc.text.split())

    for previous, current in zip(
        doc_chunks, doc_chunks[1:]
    ):

        assert previous.text.split()[-10:] == (
            current.text.split()[:10]
        )

print("\nDocuments :", len(documents))
print("Chunks :", len(chunks))
print("TEST OK")