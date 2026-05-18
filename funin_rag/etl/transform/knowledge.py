from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Iterable

from funin_rag.etl.descriptors import protein_descriptors, normalize_sequence
from funin_rag.schemas import (
    InterProHit,
    KnowledgeDocument,
    ProteinRecord,
    UniProtRecord,
)


def combine_records(
    interpro_hits: Iterable[InterProHit],
    uniprot_records: Iterable[UniProtRecord],
    interpro_entry: str,
) -> list[ProteinRecord]:
    hits_by_accession: dict[str, list[InterProHit]] = {}
    for hit in interpro_hits:
        if hit.accession:
            hits_by_accession.setdefault(hit.accession, []).append(hit)

    combined: list[ProteinRecord] = []
    for uniprot in uniprot_records:
        if not uniprot.reviewed:
            continue
        hits = hits_by_accession.get(uniprot.accession, [])
        if not hits:
            continue
        hit = hits[0]
        sequence = normalize_sequence(uniprot.sequence)
        descriptors = protein_descriptors(sequence)
        record = ProteinRecord(
            accession=uniprot.accession,
            reviewed=True,
            interpro_entry=interpro_entry,
            entry_name=uniprot.entry_name,
            protein_name=uniprot.protein_name or hit.name,
            organism_name=uniprot.organism_name or hit.scientific_name,
            organism_id=uniprot.organism_id,
            taxonomy_id=hit.taxonomy_id,
            scientific_name=hit.scientific_name,
            length=uniprot.length or hit.length,
            sequence=sequence or None,
            gene_names=uniprot.gene_names,
            ec_numbers=uniprot.ec_numbers,
            keywords=uniprot.keywords,
            go_functions=uniprot.go_functions,
            go_processes=uniprot.go_processes,
            cazy_ids=uniprot.cazy_ids,
            brenda_ids=uniprot.brenda_ids,
            pfam_ids=uniprot.pfam_ids,
            pdb_ids=uniprot.pdb_ids,
            alphafold_ids=uniprot.alphafold_ids,
            pubmed_ids=uniprot.pubmed_ids,
            doi_ids=uniprot.doi_ids,
            kinetics=uniprot.kinetics,
            ph_dependence=uniprot.ph_dependence,
            temperature_dependence=uniprot.temperature_dependence,
            function_comment=uniprot.function_comment,
            catalytic_activity=uniprot.catalytic_activity,
            signal_peptide=uniprot.signal_peptide,
            annotation_score=uniprot.annotation_score,
            descriptors=descriptors,
            interpro_locations=[location for item in hits for location in item.locations],
            source_urls={
                "interpro": f"https://www.ebi.ac.uk/interpro/entry/InterPro/{interpro_entry}/",
                "uniprot": f"https://www.uniprot.org/uniprotkb/{uniprot.accession}/entry",
            },
        )
        combined.append(record)
    return sorted(combined, key=lambda item: item.accession)


def record_to_document(record: ProteinRecord) -> KnowledgeDocument:
    fields = [
        ("Accession", record.accession),
        ("Entry name", record.entry_name),
        ("Review status", "UniProtKB reviewed Swiss-Prot"),
        ("InterPro entry", record.interpro_entry),
        ("Protein name", record.protein_name),
        ("Genes", ", ".join(record.gene_names)),
        ("Organism", record.organism_name),
        ("Taxonomy ID", record.organism_id or record.taxonomy_id),
        ("Length", record.length),
        ("EC numbers", ", ".join(record.ec_numbers)),
        ("Keywords", ", ".join(record.keywords)),
        ("GO molecular function", ", ".join(record.go_functions)),
        ("GO biological process", ", ".join(record.go_processes)),
        ("CAZy", ", ".join(record.cazy_ids)),
        ("BRENDA", ", ".join(record.brenda_ids)),
        ("Pfam", ", ".join(record.pfam_ids)),
        ("PDB", ", ".join(record.pdb_ids)),
        ("AlphaFoldDB", ", ".join(record.alphafold_ids)),
        ("Function", record.function_comment),
        ("Catalytic activity", record.catalytic_activity),
        ("Kinetics", record.kinetics),
        ("pH dependence", record.ph_dependence),
        ("Temperature dependence", record.temperature_dependence),
        ("Signal peptide", record.signal_peptide),
    ]

    descriptor_text = _format_descriptors(record.descriptors)
    sequence_text = f"Sequence: {record.sequence}" if record.sequence else None
    body = [f"{label}: {value}" for label, value in fields if value not in (None, "")]
    if descriptor_text:
        body.append(descriptor_text)
    if sequence_text:
        body.append(sequence_text)

    title = " | ".join(
        item
        for item in [record.accession, record.protein_name, record.organism_name]
        if item
    )
    return KnowledgeDocument(
        doc_id=f"uniprot:{record.accession}",
        accession=record.accession,
        title=title,
        text="\n".join(body),
        metadata={
            "accession": record.accession,
            "entry_name": record.entry_name,
            "organism": record.organism_name,
            "organism_id": record.organism_id,
            "interpro_entry": record.interpro_entry,
            "reviewed": record.reviewed,
            "ec_numbers": record.ec_numbers,
            "length": record.length,
            "source_urls": record.source_urls,
        },
    )


def records_to_documents(records: Iterable[ProteinRecord]) -> list[KnowledgeDocument]:
    return [record_to_document(record) for record in records]


def write_fasta(path: Path, records: Iterable[ProteinRecord]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with path.open("w", encoding="utf-8") as handle:
        for record in records:
            if not record.sequence:
                continue
            description = record.protein_name or record.entry_name or "GH32 protein"
            handle.write(
                f">sp|{record.accession}|{record.entry_name or record.accession} "
                f"{description} OS={record.organism_name or ''}\n"
            )
            for start in range(0, len(record.sequence), 80):
                handle.write(record.sequence[start : start + 80])
                handle.write("\n")
            count += 1
    return count


def write_summary(path: Path, records: list[ProteinRecord]) -> dict[str, object]:
    path.parent.mkdir(parents=True, exist_ok=True)
    organisms = Counter(record.organism_name or "unknown" for record in records)
    ec_numbers = Counter(ec for record in records for ec in record.ec_numbers)
    summary = {
        "total_records": len(records),
        "reviewed_records": sum(1 for record in records if record.reviewed),
        "with_sequence": sum(1 for record in records if record.sequence),
        "organisms": dict(organisms.most_common()),
        "ec_numbers": dict(ec_numbers.most_common()),
    }
    path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def _format_descriptors(descriptors: dict) -> str | None:
    if not descriptors:
        return None
    values = {
        "molecular_weight": descriptors.get("molecular_weight"),
        "charge_ph7": descriptors.get("charge_ph7"),
        "aromaticity": descriptors.get("aromaticity"),
        "gravy": descriptors.get("gravy"),
    }
    formatted = [
        f"{name}={value}" for name, value in values.items() if value is not None
    ]
    quality = descriptors.get("quality") or {}
    if quality:
        formatted.append(f"sequence_quality={quality}")
    return "Computed descriptors: " + "; ".join(formatted) if formatted else None
