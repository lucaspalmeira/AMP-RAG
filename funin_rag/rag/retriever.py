from __future__ import annotations

from pathlib import Path

from funin_rag.vector_store.local import LocalVectorStore, SearchResult


class Retriever:
    def __init__(self, store: LocalVectorStore) -> None:
        self.store = store

    @classmethod
    def from_index(cls, path: Path) -> "Retriever":
        return cls(LocalVectorStore.load(path))

    def retrieve(self, query: str, top_k: int = 5) -> list[SearchResult]:
        return self.store.search(query, top_k=top_k)
