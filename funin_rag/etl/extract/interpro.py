from __future__ import annotations

import time
from collections.abc import Iterator
from urllib.parse import urlencode

import requests

from funin_rag.schemas import InterProHit


class InterProClient:
    def __init__(
        self,
        base_url: str = "https://www.ebi.ac.uk/interpro/api",
        timeout: float = 60.0,
        sleep_seconds: float = 1.0,
        session: requests.Session | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.sleep_seconds = sleep_seconds
        self.session = session or requests.Session()

    def entry_hits(
        self,
        entry_accession: str,
        taxonomy_ids: tuple[str, ...] = (),
        source_db: str = "reviewed",
        page_size: int = 200,
    ) -> Iterator[InterProHit]:
        taxon_scope = taxonomy_ids or (None,)
        seen: set[tuple[str, str | None]] = set()
        for taxonomy_id in taxon_scope:
            url = self._entry_url(entry_accession, source_db, taxonomy_id, page_size)
            for hit in self._paginate(url):
                key = (hit.accession, taxonomy_id)
                if key in seen:
                    continue
                seen.add(key)
                yield hit

    def _entry_url(
        self,
        entry_accession: str,
        source_db: str,
        taxonomy_id: str | None,
        page_size: int,
    ) -> str:
        entry_accession = entry_accession.lower()
        path = f"/protein/{source_db}/entry/interpro/{entry_accession}"
        if taxonomy_id:
            path += f"/taxonomy/uniprot/{taxonomy_id}"
        return f"{self.base_url}{path}/?{urlencode({'page_size': page_size})}"

    def _paginate(self, first_url: str) -> Iterator[InterProHit]:
        next_url: str | None = first_url
        while next_url:
            response = self.session.get(
                next_url,
                headers={"Accept": "application/json"},
                timeout=self.timeout,
            )
            if response.status_code == 204:
                return
            if response.status_code == 408:
                time.sleep(max(self.sleep_seconds, 61.0))
                continue
            response.raise_for_status()
            payload = response.json()
            for item in payload.get("results", []):
                yield parse_interpro_hit(item)
            next_url = payload.get("next")
            if next_url:
                time.sleep(self.sleep_seconds)


def parse_interpro_hit(item: dict) -> InterProHit:
    metadata = item.get("metadata") or {}
    organism = metadata.get("source_organism") or {}
    entries = item.get("entries") or []
    entry = entries[0] if entries else {}
    locations = entry.get("entry_protein_locations") or []
    return InterProHit(
        accession=str(metadata.get("accession") or ""),
        source_database=metadata.get("source_database"),
        name=metadata.get("name"),
        taxonomy_id=str(organism.get("taxId")) if organism.get("taxId") else None,
        scientific_name=organism.get("scientificName"),
        length=_safe_int(metadata.get("length")),
        interpro_accession=entry.get("accession"),
        locations=locations,
        raw=item,
    )


def _safe_int(value: object) -> int | None:
    try:
        return int(value) if value is not None and value != "" else None
    except (TypeError, ValueError):
        return None
