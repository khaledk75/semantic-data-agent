from src.rag.loader import load_documents

documents = load_documents(
    "data/documents/catalog.json"
)

for doc in documents:
    print(
        doc.id,
        "|",
        doc.title,
        "|",
        doc.metadata,
        "|",
        f"{len(doc.text)} caracteres"
    )

assert len(documents) == 6

print("\nDocuments charges :", len(documents))
print("TEST OK")