from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


JsonDict = dict[str, Any]


@dataclass
class InterProHit:
    accession: str
    source_database: str | None = None
    name: str | None = None
    taxonomy_id: str | None = None
    scientific_name: str | None = None
    length: int | None = None
    interpro_accession: str | None = None
    locations: list[JsonDict] = field(default_factory=list)
    raw: JsonDict = field(default_factory=dict)

    def to_dict(self) -> JsonDict:
        return asdict(self)

    @classmethod
    def from_dict(cls, payload: JsonDict) -> "InterProHit":
        return cls(**payload)


@dataclass
class UniProtRecord:
    accession: str
    reviewed: bool
    entry_name: str | None = None
    protein_name: str | None = None
    gene_names: list[str] = field(default_factory=list)
    organism_name: str | None = None
    organism_id: str | None = None
    length: int | None = None
    sequence: str | None = None
    ec_numbers: list[str] = field(default_factory=list)
    kinetics: str | None = None
    ph_dependence: str | None = None
    temperature_dependence: str | None = None
    mass: float | None = None
    keywords: list[str] = field(default_factory=list)
    keyword_ids: list[str] = field(default_factory=list)
    annotation_score: str | None = None
    pubmed_ids: list[str] = field(default_factory=list)
    doi_ids: list[str] = field(default_factory=list)
    protein_families: list[str] = field(default_factory=list)
    alphafold_ids: list[str] = field(default_factory=list)
    pdb_ids: list[str] = field(default_factory=list)
    gene_ids: list[str] = field(default_factory=list)
    brenda_ids: list[str] = field(default_factory=list)
    pfam_ids: list[str] = field(default_factory=list)
    go_functions: list[str] = field(default_factory=list)
    go_processes: list[str] = field(default_factory=list)
    signal_peptide: str | None = None
    cazy_ids: list[str] = field(default_factory=list)
    interpro_ids: list[str] = field(default_factory=list)
    function_comment: str | None = None
    catalytic_activity: str | None = None
    date_modified: str | None = None
    raw: JsonDict = field(default_factory=dict)

    def to_dict(self) -> JsonDict:
        return asdict(self)

    @classmethod
    def from_dict(cls, payload: JsonDict) -> "UniProtRecord":
        return cls(**payload)


@dataclass
class ProteinRecord:
    accession: str
    reviewed: bool
    interpro_entry: str
    entry_name: str | None = None
    protein_name: str | None = None
    organism_name: str | None = None
    organism_id: str | None = None
    taxonomy_id: str | None = None
    scientific_name: str | None = None
    length: int | None = None
    sequence: str | None = None
    gene_names: list[str] = field(default_factory=list)
    ec_numbers: list[str] = field(default_factory=list)
    keywords: list[str] = field(default_factory=list)
    go_functions: list[str] = field(default_factory=list)
    go_processes: list[str] = field(default_factory=list)
    cazy_ids: list[str] = field(default_factory=list)
    brenda_ids: list[str] = field(default_factory=list)
    pfam_ids: list[str] = field(default_factory=list)
    pdb_ids: list[str] = field(default_factory=list)
    alphafold_ids: list[str] = field(default_factory=list)
    pubmed_ids: list[str] = field(default_factory=list)
    doi_ids: list[str] = field(default_factory=list)
    kinetics: str | None = None
    ph_dependence: str | None = None
    temperature_dependence: str | None = None
    function_comment: str | None = None
    catalytic_activity: str | None = None
    signal_peptide: str | None = None
    annotation_score: str | None = None
    descriptors: JsonDict = field(default_factory=dict)
    interpro_locations: list[JsonDict] = field(default_factory=list)
    source_urls: JsonDict = field(default_factory=dict)

    def to_dict(self) -> JsonDict:
        return asdict(self)

    @classmethod
    def from_dict(cls, payload: JsonDict) -> "ProteinRecord":
        return cls(**payload)


@dataclass
class KnowledgeDocument:
    doc_id: str
    accession: str
    title: str
    text: str
    metadata: JsonDict = field(default_factory=dict)

    def to_dict(self) -> JsonDict:
        return asdict(self)

    @classmethod
    def from_dict(cls, payload: JsonDict) -> "KnowledgeDocument":
        return cls(**payload)
