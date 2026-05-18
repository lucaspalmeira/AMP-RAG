from __future__ import annotations

from funin_rag.vector_store.local import SearchResult


class ExtractiveGenerator:
    def answer(self, question: str, contexts: list[SearchResult]) -> str:
        if not contexts:
            return (
                "Nao encontrei registros GH32 revisados na base local para responder "
                "a essa pergunta. Rode o pipeline de ingestao antes da consulta."
            )

        lines = [
            "Resposta baseada apenas nos registros GH32 revisados recuperados:",
            "",
        ]
        for index, result in enumerate(contexts, start=1):
            doc = result.document
            excerpt = _best_excerpt(question, doc.text)
            lines.append(
                f"{index}. {doc.title} (score={result.score:.3f})\n{excerpt}"
            )
        lines.append("")
        lines.append(
            "Use os acessos UniProt acima como citacoes primarias e valide "
            "qualquer conclusao experimental antes de uso cientifico."
        )
        return "\n\n".join(lines)


def _best_excerpt(question: str, text: str, max_chars: int = 900) -> str:
    terms = {term.lower() for term in question.split() if len(term) > 2}
    paragraphs = [line.strip() for line in text.splitlines() if line.strip()]
    if not paragraphs:
        return ""
    ranked = []
    for paragraph in paragraphs:
        lower = paragraph.lower()
        score = sum(1 for term in terms if term in lower)
        ranked.append((score, paragraph))
    ranked.sort(key=lambda item: item[0], reverse=True)
    selected = [paragraph for score, paragraph in ranked[:6] if score > 0]
    if not selected:
        selected = paragraphs[:6]
    excerpt = "\n".join(selected)
    return excerpt[:max_chars].rstrip()
