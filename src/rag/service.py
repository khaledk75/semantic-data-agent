from src.rag.vector_store import load_index
from src.rag.answer import answer_rag


class DocumentSearch:

    def __init__(self, embedder, llm, index_dir):

        self.embedder = embedder
        self.llm = llm
        self.index_dir = index_dir

    def __call__(self, question: str) -> dict:

        index, metadata = load_index(
            self.index_dir
        )

        if self.embedder.model != metadata["model"]:
            raise ValueError("Modele embedding incompatible")

        if self.embedder.dimensions != metadata["dimensions"]:
            raise ValueError("Dimensions incompatibles")

        return answer_rag(
            question,
            self.embedder,
            index,
            metadata,
            self.llm
        )