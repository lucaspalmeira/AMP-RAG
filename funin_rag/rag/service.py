from __future__ import annotations

from pathlib import Path

from funin_rag.rag.generator import ExtractiveGenerator
from funin_rag.rag.retriever import Retriever


class RAGService:
    def __init__(self, retriever: Retriever, generator: ExtractiveGenerator | None = None):
        self.retriever = retriever
        self.generator = generator or ExtractiveGenerator()

    @classmethod
    def from_index(cls, path: Path) -> "RAGService":
        return cls(Retriever.from_index(path))

    def search(self, query: str, top_k: int = 5) -> list[dict]:
        results = self.retriever.retrieve(query, top_k=top_k)
        return self.retriever.store.to_search_payload(results)

    def ask(self, question: str, top_k: int = 5) -> dict:
        results = self.retriever.retrieve(question, top_k=top_k)
        return {
            "question": question,
            "answer": self.generator.answer(question, results),
            "contexts": self.retriever.store.to_search_payload(results),
        }
