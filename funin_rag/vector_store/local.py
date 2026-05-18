from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from funin_rag.embeddings.hashing import HashingEmbedder
from funin_rag.schemas import KnowledgeDocument


@dataclass
class SearchResult:
    document: KnowledgeDocument
    score: float


class LocalVectorStore:
    def __init__(
        self,
        documents: list[KnowledgeDocument],
        vectors: list[list[float]],
        embedding_dim: int,
        kmer_size: int,
    ) -> None:
        if len(documents) != len(vectors):
            raise ValueError("documents and vectors must have the same length")
        self.documents = documents
        self.vectors = vectors
        self.embedding_dim = embedding_dim
        self.kmer_size = kmer_size
        self.embedder = HashingEmbedder(dim=embedding_dim, kmer_size=kmer_size)

    @classmethod
    def build(
        cls,
        documents: list[KnowledgeDocument],
        embedding_dim: int = 768,
        kmer_size: int = 3,
    ) -> "LocalVectorStore":
        embedder = HashingEmbedder(dim=embedding_dim, kmer_size=kmer_size)
        vectors = [
            embedder.embed_document(
                document.text,
                sequence=str(document.metadata.get("sequence") or _sequence_from_text(document.text)),
            )
            for document in documents
        ]
        return cls(documents, vectors, embedding_dim, kmer_size)

    def search(self, query: str, top_k: int = 5) -> list[SearchResult]:
        if top_k <= 0:
            return []
        query_vector = self.embedder.embed_query(query)
        scored = [
            SearchResult(document=document, score=_dot(query_vector, vector))
            for document, vector in zip(self.documents, self.vectors, strict=True)
        ]
        scored.sort(key=lambda item: item.score, reverse=True)
        return scored[:top_k]

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "embedding": {
                "provider": "hashing",
                "dim": self.embedding_dim,
                "kmer_size": self.kmer_size,
            },
            "documents": [document.to_dict() for document in self.documents],
            "vectors": self.vectors,
        }
        path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "LocalVectorStore":
        payload = json.loads(path.read_text(encoding="utf-8"))
        embedding = payload.get("embedding") or {}
        documents = [
            KnowledgeDocument.from_dict(item) for item in payload.get("documents", [])
        ]
        vectors = payload.get("vectors", [])
        return cls(
            documents=documents,
            vectors=vectors,
            embedding_dim=int(embedding.get("dim") or 768),
            kmer_size=int(embedding.get("kmer_size") or 3),
        )

    def to_search_payload(self, results: list[SearchResult]) -> list[dict]:
        return [
            {
                "score": result.score,
                "document": asdict(result.document),
            }
            for result in results
        ]


def _dot(left: list[float], right: list[float]) -> float:
    return float(sum(a * b for a, b in zip(left, right, strict=True)))


def _sequence_from_text(text: str) -> str:
    marker = "Sequence: "
    for line in text.splitlines():
        if line.startswith(marker):
            return line[len(marker) :].strip()
    return ""
