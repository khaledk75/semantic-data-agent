import json
import unittest
import tempfile
import faiss
import numpy as np

from pathlib import Path
from dataclasses import asdict

from src.rag.loader import load_documents
from src.rag.chunker import chunk_documents
from src.rag.vector_store import build_index, load_index
from src.rag.retriever import retrieve
from src.rag.hybrid import bm25_search, hybrid_search
from src.rag.answer import answer_rag
from src.llm.base import ToolCall
from src.agent.responder import answer_question


ROOT = Path(__file__).resolve().parents[1]


class FakeEmbedder:

    model = "test-embedding-model"
    dimensions = 3

    def embed_query(self, text):
        return [1.0, 0.0, 0.0]


class FakeLLM:

    def __init__(
        self,
        relevant=True,
        invalid_citation=False
    ):
        self.relevant = relevant
        self.invalid_citation = invalid_citation
        self.calls = 0

    def select_tool(self, prompt, tools):

        return ToolCall(
            "search_documents",
            {"question": "Station 47"}
        )

    def generate_json(self, prompt, schema):

        self.calls += 1

        properties = schema["properties"]

        if "ranking" in properties:

            ids = properties["ranking"]["items"][
                "properties"
            ]["chunk_id"]["enum"]

            return {
                "ranking": [
                    {
                        "chunk_id": chunk_id,
                        "relevance": (
                            3 if self.relevant
                            and chunk_id.startswith("FILM-001")
                            else 0
                        )
                    }
                    for chunk_id in ids
                ]
            }

        ids = properties["source_ids"]["items"]["enum"]

        return {
            "supported": True,
            "answer": "L'intelligence artificielle est Helios.",
            "source_ids": [
                "UNKNOWN" if self.invalid_citation
                else ids[0]
            ]
        }


class TestRAG(unittest.TestCase):

    def setUp(self):

        self.documents = load_documents(
            ROOT / "data/documents/catalog.json"
        )

        self.chunks = chunk_documents(self.documents)

        self.records = [
            {
                "chunk": asdict(chunk),
                "vector": (
                    [1.0, 0.0, 0.0]
                    if chunk.document_id == "FILM-001"
                    else [0.0, 1.0, 0.0]
                )
            }
            for chunk in self.chunks
        ]

        self.metadata = {
            "model": "test-embedding-model",
            "dimensions": 3,
            "chunks": [
                record["chunk"]
                for record in self.records
            ]
        }

        self.index = faiss.IndexFlatIP(3)

        vectors = np.array(
            [record["vector"] for record in self.records],
            dtype=np.float32
        )

        self.index.add(vectors)

        self.embedder = FakeEmbedder()

    def test_documents(self):

        self.assertEqual(len(self.documents), 6)

    def test_chunks(self):

        self.assertEqual(len(self.chunks), 12)

        self.assertEqual(
            len({chunk.id for chunk in self.chunks}),
            12
        )

        for chunk in self.chunks:
            self.assertLessEqual(
                len(chunk.text.split()), 45
            )

    def test_overlap(self):

        first = self.chunks[0].text.split()
        second = self.chunks[1].text.split()

        self.assertEqual(
            first[-10:],
            second[:10]
        )

    def test_index_persistence(self):

        with tempfile.TemporaryDirectory() as directory:

            path = Path(directory)

            embeddings_file = path / "embeddings.json"

            payload = {
                "model": "test-embedding-model",
                "dimensions": 3,
                "records": self.records
            }

            embeddings_file.write_text(
                json.dumps(payload),
                encoding="utf-8"
            )

            build_index(
                str(embeddings_file),
                directory
            )

            index, metadata = load_index(directory)

            self.assertEqual(index.ntotal, 12)
            self.assertEqual(index.d, 3)

            self.assertEqual(
                len(metadata["chunks"]), 12
            )

    def test_vector_retrieval(self):

        results = retrieve(
            "Station 47",
            self.embedder,
            self.index,
            self.metadata
        )

        self.assertEqual(
            results[0].chunk["document_id"],
            "FILM-001"
        )

    def test_bm25(self):

        results = bm25_search(
            "ORION-9",
            self.metadata["chunks"]
        )

        self.assertEqual(
            results[0].chunk["document_id"],
            "FILM-002"
        )

    def test_hybrid_search(self):

        results = hybrid_search(
            "Station 47",
            self.embedder,
            self.index,
            self.metadata
        )

        self.assertEqual(
            results[0].chunk["document_id"],
            "FILM-001"
        )

    def test_rag_answer(self):

        result = answer_rag(
            "Station 47",
            self.embedder,
            self.index,
            self.metadata,
            FakeLLM()
        )

        self.assertEqual(result["status"], "ok")

        self.assertTrue(result["sources"])

        self.assertIn("Helios", result["answer"])

    def test_invalid_citation(self):

        with self.assertRaises(ValueError):

            answer_rag(
                "Station 47",
                self.embedder,
                self.index,
                self.metadata,
                FakeLLM(invalid_citation=True)
            )

    def test_no_relevant_documents(self):

        llm = FakeLLM(relevant=False)

        result = answer_rag(
            "Question hors perimetre",
            self.embedder,
            self.index,
            self.metadata,
            llm
        )

        self.assertEqual(result["status"], "unsupported")
        self.assertEqual(result["sources"], [])
        self.assertEqual(llm.calls, 1)

    def test_unified_agent(self):

        llm = FakeLLM()

        def document_search(question):

            return answer_rag(
                question,
                self.embedder,
                self.index,
                self.metadata,
                llm
            )

        result = answer_question(
            "Station 47",
            {},
            llm,
            None,
            document_search
        )

        self.assertEqual(
            result["tool"], "search_documents"
        )

        self.assertEqual(result["status"], "ok")
        self.assertTrue(result["sources"])


if __name__ == "__main__":
    unittest.main()