from typing import Protocol

from google import genai
from google.genai import types


class Embedder(Protocol):

    def embed_documents(
        self, texts: list[str]
    ) -> list[list[float]]:
        ...

    def embed_query(
        self, text: str
    ) -> list[float]:
        ...


class GeminiEmbedder:

    def __init__(
        self,
        api_key: str,
        model: str,
        dimensions: int = 768
    ):

        self.client = genai.Client(api_key=api_key)
        self.model = model
        self.dimensions = dimensions

    def _embed(
        self,
        texts: list[str],
        task_type: str
    ) -> list[list[float]]:

        if not texts:
            return []

        response = self.client.models.embed_content(
            model=self.model,
            contents=texts,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=self.dimensions
            )
        )

        vectors = [
            list(embedding.values)
            for embedding in response.embeddings
        ]

        if len(vectors) != len(texts):
            raise ValueError("Nombre de vecteurs incorrect")

        if any(
            len(vector) != self.dimensions
            for vector in vectors
        ):
            raise ValueError("Dimensions incorrectes")

        return vectors

    def embed_documents(
        self, texts: list[str]
    ) -> list[list[float]]:

        return self._embed(
            texts, "RETRIEVAL_DOCUMENT"
        )

    def embed_query(
        self, text: str
    ) -> list[float]:

        return self._embed(
            [text], "RETRIEVAL_QUERY"
        )[0]