import json
import faiss
import numpy as np

from pathlib import Path


def build_index(
    embeddings_path: str,
    index_dir: str
):

    with open(embeddings_path, encoding="utf-8") as file:
        payload = json.load(file)

    records = payload["records"]
    dimensions = payload["dimensions"]

    vectors = np.array(
        [record["vector"] for record in records],
        dtype=np.float32
    )

    if vectors.shape != (len(records), dimensions):
        raise ValueError("Dimensions invalides")

    if not np.isfinite(vectors).all():
        raise ValueError("Vecteurs invalides")

    if np.any(np.linalg.norm(vectors, axis=1) == 0):
        raise ValueError("Vecteur nul")

    faiss.normalize_L2(vectors)

    index = faiss.IndexFlatIP(dimensions)

    index.add(vectors)

    metadata = {
        "model": payload["model"],
        "dimensions": dimensions,
        "chunks": [
            record["chunk"]
            for record in records
        ]
    }

    output = Path(index_dir)

    output.mkdir(
        parents=True,
        exist_ok=True
    )

    faiss.write_index(
        index,
        str(output / "index.faiss")
    )

    with open(
        output / "metadata.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            metadata,
            file,
            ensure_ascii=False,
            indent=2
        )

    return index


def load_index(index_dir: str):

    path = Path(index_dir)

    index = faiss.read_index(
        str(path / "index.faiss")
    )

    with open(
        path / "metadata.json",
        encoding="utf-8"
    ) as file:

        metadata = json.load(file)

    if index.ntotal != len(metadata["chunks"]):
        raise ValueError("Index et metadonnees incoherents")

    if index.d != metadata["dimensions"]:
        raise ValueError("Dimensions incoherentes")

    return index, metadata