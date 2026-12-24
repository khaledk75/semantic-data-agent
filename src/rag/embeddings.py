from typing import Protocol

from google import genai
from google.genai import types

from src.agent.usage import UsageTracker
from src.llm.retry import call_with_retry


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
        dimensions: int = 768,
        usage: UsageTracker | None = None
    ):

        self.client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                retry_options=types.HttpRetryOptions(
                    attempts=1
                )
            )
        )

        self.model = model
        self.dimensions = dimensions
        self.usage = usage

    def _embed(
        self,
        texts: list[str],
        task_type: str
    ) -> list[list[float]]:

        if not texts:
            return []

        def send():

            if self.usage is not None:
                self.usage.embedding_calls += 1

            return self.client.models.embed_content(
                model=self.model,
                contents=texts,
                config=types.EmbedContentConfig(
                    task_type=task_type,
                    output_dimensionality=self.dimensions
                )
            )

        response = call_with_retry(
            send,
            usage=self.usage
        )

        if self.usage is not None:
            self.usage.record_embedding(response)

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
