from __future__ import annotations

import csv
import io
import time
from collections.abc import Iterable, Iterator

import requests

from funin_rag.config import DEFAULT_UNIPROT_FIELDS
from funin_rag.schemas import UniProtRecord


class UniProtClient:
    def __init__(
        self,
        base_url: str = "https://rest.uniprot.org",
        timeout: float = 60.0,
        sleep_seconds: float = 1.0,
        session: requests.Session | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.sleep_seconds = sleep_seconds
        self.session = session or requests.Session()

    def records_by_accession(
        self,
        accessions: Iterable[str],
        fields: tuple[str, ...] = DEFAULT_UNIPROT_FIELDS,
        batch_size: int = 50,
        reviewed_only: bool = True,
    ) -> Iterator[UniProtRecord]:
        accession_list = sorted({item.strip() for item in accessions if item.strip()})
        for batch in _chunks(accession_list, batch_size):
            query = build_accession_query(batch, reviewed_only=reviewed_only)
            text = self._search_tsv(query, fields)
            for row in csv.DictReader(io.StringIO(text), delimiter="\t"):
                record = parse_uniprot_row(row)
                if reviewed_only and not record.reviewed:
                    continue
                yield record
            time.sleep(self.sleep_seconds)

    def _search_tsv(self, query: str, fields: tuple[str, ...]) -> str:
        response = self.session.get(
            f"{self.base_url}/uniprotkb/search",
            params={
                "query": query,
                "fields": ",".join(fields),
                "format": "tsv",
                "size": 500,
            },
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.text


def build_accession_query(accessions: list[str], reviewed_only: bool = True) -> str:
    if not accessions:
        raise ValueError("At least one accession is required")
    terms = " OR ".join(f"accession:{accession}" for accession in accessions)
    query = f"({terms})"
    if reviewed_only:
        query = f"{query} AND reviewed:true"
    return query


def parse_uniprot_row(row: dict[str, str]) -> UniProtRecord:
    accession = row.get("Entry") or row.get("accession") or ""
    reviewed_value = row.get("Reviewed") or row.get("reviewed") or ""
    return UniProtRecord(
        accession=accession,
        reviewed=reviewed_value.strip().lower() in {"reviewed", "true", "yes"},
        entry_name=_none(row.get("Entry Name")),
        protein_name=_none(row.get("Protein names")),
        gene_names=_split_words(row.get("Gene Names")),
        organism_name=_none(row.get("Organism")),
        organism_id=_none(row.get("Organism (ID)")),
        length=_safe_int(row.get("Length")),
        sequence=_none(row.get("Sequence")),
        ec_numbers=_split_semicolon(row.get("EC number")),
        kinetics=_none(row.get("Kinetics")),
        ph_dependence=_none(row.get("pH dependence")),
        temperature_dependence=_none(row.get("Temperature dependence")),
        mass=_safe_float(row.get("Mass")),
        keywords=_split_semicolon(row.get("Keywords")),
        keyword_ids=_split_semicolon(row.get("Keyword ID")),
        annotation_score=_none(row.get("Annotation")),
        pubmed_ids=_split_semicolon(row.get("PubMed ID")),
        doi_ids=_split_semicolon(row.get("DOI ID")),
        protein_families=_split_semicolon(row.get("Protein families")),
        alphafold_ids=_split_semicolon(row.get("AlphaFoldDB")),
        pdb_ids=_split_semicolon(row.get("PDB")),
        gene_ids=_split_semicolon(row.get("GeneID")),
        brenda_ids=_split_semicolon(row.get("BRENDA")),
        pfam_ids=_split_semicolon(row.get("Pfam")),
        go_functions=_split_semicolon(row.get("Gene Ontology (molecular function)")),
        go_processes=_split_semicolon(row.get("Gene Ontology (biological process)")),
        signal_peptide=_none(row.get("Signal peptide")),
        cazy_ids=_split_semicolon(row.get("CAZy")),
        interpro_ids=_split_semicolon(row.get("InterPro")),
        function_comment=_none(row.get("Function [CC]")),
        catalytic_activity=_none(row.get("Catalytic activity")),
        date_modified=_none(row.get("Date of last modification")),
        raw=row,
    )


def _chunks(items: list[str], size: int) -> Iterator[list[str]]:
    if size <= 0:
        raise ValueError("batch_size must be positive")
    for start in range(0, len(items), size):
        yield items[start : start + size]


def _none(value: str | None) -> str | None:
    if value is None:
        return None
    value = value.strip()
    return value or None


def _split_semicolon(value: str | None) -> list[str]:
    if not value:
        return []
    return [item.strip() for item in value.split(";") if item.strip()]


def _split_words(value: str | None) -> list[str]:
    if not value:
        return []
    return [item.strip() for item in value.replace(";", " ").split() if item.strip()]


def _safe_int(value: object) -> int | None:
    try:
        return int(str(value).replace(",", "")) if value not in (None, "") else None
    except (TypeError, ValueError):
        return None


def _safe_float(value: object) -> float | None:
    try:
        return float(str(value).replace(",", "")) if value not in (None, "") else None
    except (TypeError, ValueError):
        return None
