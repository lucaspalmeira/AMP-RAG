from __future__ import annotations

import hashlib
import math
import re
from collections.abc import Iterable

from funin_rag.etl.descriptors import VALID_AA, normalize_sequence


TOKEN_RE = re.compile(r"[A-Za-z0-9_.:-]+")


class HashingEmbedder:
    """Small deterministic embedder for local RAG prototyping.

    It combines word tokens from annotations with amino-acid k-mers from protein
    sequences. This is intentionally lightweight; a pLM embedder can replace this
    class without changing the vector store contract.
    """

    def __init__(self, dim: int = 768, kmer_size: int = 3) -> None:
        if dim <= 0:
            raise ValueError("dim must be positive")
        if kmer_size <= 0:
            raise ValueError("kmer_size must be positive")
        self.dim = dim
        self.kmer_size = kmer_size

    def embed_document(self, text: str, sequence: str | None = None) -> list[float]:
        vector = [0.0] * self.dim
        self._add_tokens(vector, self._word_tokens(text), weight=1.0)
        self._add_tokens(vector, self._kmers(sequence), weight=1.5)
        return _normalize(vector)

    def embed_query(self, query: str) -> list[float]:
        vector = [0.0] * self.dim
        self._add_tokens(vector, self._word_tokens(query), weight=1.0)
        possible_sequence = _extract_sequence_like_query(query)
        self._add_tokens(vector, self._kmers(possible_sequence), weight=1.5)
        return _normalize(vector)

    def _word_tokens(self, text: str) -> Iterable[str]:
        for token in TOKEN_RE.findall(text.lower()):
            if len(token) > 1:
                yield f"w:{token}"

    def _kmers(self, sequence: str | None) -> Iterable[str]:
        seq = normalize_sequence(sequence)
        if len(seq) < self.kmer_size:
            return
        for start in range(0, len(seq) - self.kmer_size + 1):
            kmer = seq[start : start + self.kmer_size]
            if set(kmer) <= VALID_AA:
                yield f"k:{kmer}"

    def _add_tokens(
        self,
        vector: list[float],
        tokens: Iterable[str] | None,
        weight: float,
    ) -> None:
        if tokens is None:
            return
        for token in tokens:
            index, sign = _hash_token(token, self.dim)
            vector[index] += sign * weight


def _hash_token(token: str, dim: int) -> tuple[int, float]:
    digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
    value = int.from_bytes(digest, "big")
    return value % dim, 1.0 if value & 1 else -1.0


def _normalize(vector: list[float]) -> list[float]:
    norm = math.sqrt(sum(value * value for value in vector))
    if norm == 0.0:
        return vector
    return [value / norm for value in vector]


def _extract_sequence_like_query(query: str) -> str | None:
    compact = normalize_sequence(query)
    if len(compact) < 18:
        return None
    aa_count = sum(1 for char in compact if char in VALID_AA)
    return compact if aa_count / len(compact) > 0.85 else None
