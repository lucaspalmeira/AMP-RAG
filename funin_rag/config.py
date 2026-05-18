from __future__ import annotations

import json
import os
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any


DEFAULT_UNIPROT_FIELDS = (
    "accession",
    "reviewed",
    "id",
    "protein_name",
    "gene_names",
    "organism_name",
    "organism_id",
    "length",
    "ec",
    "kinetics",
    "ph_dependence",
    "temp_dependence",
    "mass",
    "keyword",
    "keywordid",
    "annotation_score",
    "lit_pubmed_id",
    "lit_doi_id",
    "protein_families",
    "xref_alphafolddb",
    "xref_pdb",
    "xref_geneid",
    "xref_brenda",
    "xref_pfam",
    "go_f",
    "go_p",
    "ft_signal",
    "xref_cazy",
    "xref_interpro",
    "cc_function",
    "cc_catalytic_activity",
    "sequence",
    "date_modified",
)


@dataclass(frozen=True)
class Settings:
    interpro_entry: str = "IPR001362"
    taxonomy_ids: tuple[str, ...] = ("2", "4751")
    interpro_base_url: str = "https://www.ebi.ac.uk/interpro/api"
    interpro_source_db: str = "reviewed"
    interpro_page_size: int = 200
    uniprot_base_url: str = "https://rest.uniprot.org"
    uniprot_fields: tuple[str, ...] = DEFAULT_UNIPROT_FIELDS
    uniprot_batch_size: int = 50
    http_timeout: float = 60.0
    sleep_seconds: float = 1.0
    data_dir: Path = Path("data")
    embedding_dim: int = 768
    kmer_size: int = 3
    mongodb_uri: str = "mongodb://localhost:27017/"
    mongodb_db: str = "funin_rag"

    @property
    def raw_dir(self) -> Path:
        return self.data_dir / "raw"

    @property
    def processed_dir(self) -> Path:
        return self.data_dir / "processed"

    @property
    def vector_dir(self) -> Path:
        return self.data_dir / "vector_store"

    @property
    def raw_interpro_file(self) -> Path:
        return self.raw_dir / "interpro_gh32_reviewed.jsonl"

    @property
    def raw_uniprot_file(self) -> Path:
        return self.raw_dir / "uniprot_gh32_reviewed.jsonl"

    @property
    def accession_file(self) -> Path:
        return self.raw_dir / "interpro_accessions.txt"

    @property
    def records_file(self) -> Path:
        return self.processed_dir / "gh32_records.jsonl"

    @property
    def knowledge_file(self) -> Path:
        return self.processed_dir / "knowledge_base.jsonl"

    @property
    def fasta_file(self) -> Path:
        return self.processed_dir / "gh32_reviewed.fasta"

    @property
    def summary_file(self) -> Path:
        return self.processed_dir / "summary.json"

    @property
    def index_file(self) -> Path:
        return self.vector_dir / "gh32_index.json"

    def ensure_dirs(self) -> None:
        self.raw_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)
        self.vector_dir.mkdir(parents=True, exist_ok=True)


def _split_csv(value: str | None) -> tuple[str, ...]:
    if not value:
        return ()
    return tuple(item.strip() for item in value.split(",") if item.strip())


def _read_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)
    if not isinstance(payload, dict):
        raise ValueError(f"Config file must contain a JSON object: {path}")
    return payload


def settings_from_env(config_path: str | Path | None = None) -> Settings:
    values: dict[str, Any] = {}
    if config_path:
        values.update(_read_json(Path(config_path)))

    prefix = "FUNIN_RAG_"
    env = os.environ
    if env.get(prefix + "INTERPRO_ENTRY"):
        values["interpro_entry"] = env[prefix + "INTERPRO_ENTRY"]
    if env.get(prefix + "TAXONOMY_IDS") is not None:
        values["taxonomy_ids"] = _split_csv(env[prefix + "TAXONOMY_IDS"])
    if env.get(prefix + "DATA_DIR"):
        values["data_dir"] = Path(env[prefix + "DATA_DIR"])
    if env.get(prefix + "INTERPRO_PAGE_SIZE"):
        values["interpro_page_size"] = int(env[prefix + "INTERPRO_PAGE_SIZE"])
    if env.get(prefix + "UNIPROT_BATCH_SIZE"):
        values["uniprot_batch_size"] = int(env[prefix + "UNIPROT_BATCH_SIZE"])
    if env.get(prefix + "EMBEDDING_DIM"):
        values["embedding_dim"] = int(env[prefix + "EMBEDDING_DIM"])
    if env.get(prefix + "HTTP_TIMEOUT"):
        values["http_timeout"] = float(env[prefix + "HTTP_TIMEOUT"])
    if env.get(prefix + "SLEEP_SECONDS"):
        values["sleep_seconds"] = float(env[prefix + "SLEEP_SECONDS"])
    if env.get(prefix + "MONGODB_URI"):
        values["mongodb_uri"] = env[prefix + "MONGODB_URI"]
    if env.get(prefix + "MONGODB_DB"):
        values["mongodb_db"] = env[prefix + "MONGODB_DB"]

    if "data_dir" in values and not isinstance(values["data_dir"], Path):
        values["data_dir"] = Path(values["data_dir"])
    if "taxonomy_ids" in values and isinstance(values["taxonomy_ids"], list):
        values["taxonomy_ids"] = tuple(str(item) for item in values["taxonomy_ids"])

    return replace(Settings(), **values)
