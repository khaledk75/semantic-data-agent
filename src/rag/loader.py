import json

from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class Document:
    id: str
    title: str
    text: str
    source: str
    metadata: dict

def load_documents(path: str | Path) -> list[Document]:

    path = Path(path)

    with open(path, encoding="utf-8") as file:
        records = json.load(file)

    documents = []
    seen_ids = set()

    for record in records:

        document_id = record["id"]

        if document_id in seen_ids:
            raise ValueError(f"Document duplique : {document_id}")

        if not record["text"].strip():
            raise ValueError(f"Document vide : {document_id}")

        seen_ids.add(document_id)

        document = Document(
            id=document_id,
            title=record["title"],
            text=record["text"],
            source=f"{path.name}#{document_id}",
            metadata={
                "type": record["type"],
                "year": record["year"]
            }
        )

        documents.append(document)

    return documents