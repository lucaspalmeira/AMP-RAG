from __future__ import annotations

from dataclasses import dataclass

from funin_rag.config import Settings
from funin_rag.etl.extract.interpro import InterProClient
from funin_rag.etl.extract.uniprot import UniProtClient
from funin_rag.etl.load.jsonl import write_jsonl
from funin_rag.etl.transform.knowledge import (
    combine_records,
    records_to_documents,
    write_fasta,
    write_summary,
)
from funin_rag.schemas import InterProHit, ProteinRecord, UniProtRecord
from funin_rag.vector_store.local import LocalVectorStore


@dataclass
class PipelineResult:
    interpro_hits: int
    accessions: int
    uniprot_records: int
    protein_records: int
    documents: int
    fasta_records: int
    index_path: str


class GH32Pipeline:
    def __init__(
        self,
        settings: Settings,
        interpro_client: InterProClient | None = None,
        uniprot_client: UniProtClient | None = None,
    ) -> None:
        self.settings = settings
        self.interpro_client = interpro_client or InterProClient(
            base_url=settings.interpro_base_url,
            timeout=settings.http_timeout,
            sleep_seconds=settings.sleep_seconds,
        )
        self.uniprot_client = uniprot_client or UniProtClient(
            base_url=settings.uniprot_base_url,
            timeout=settings.http_timeout,
            sleep_seconds=settings.sleep_seconds,
        )

    def run(self, limit: int | None = None) -> PipelineResult:
        self.settings.ensure_dirs()

        interpro_hits = list(self._extract_interpro(limit=limit))
        accessions = sorted({hit.accession for hit in interpro_hits if hit.accession})
        self._write_accessions(accessions)
        write_jsonl(self.settings.raw_interpro_file, (hit.to_dict() for hit in interpro_hits))

        uniprot_records = list(self._extract_uniprot(accessions))
        write_jsonl(
            self.settings.raw_uniprot_file,
            (record.to_dict() for record in uniprot_records),
        )

        protein_records = combine_records(
            interpro_hits=interpro_hits,
            uniprot_records=uniprot_records,
            interpro_entry=self.settings.interpro_entry,
        )
        write_jsonl(
            self.settings.records_file,
            (record.to_dict() for record in protein_records),
        )

        documents = records_to_documents(protein_records)
        write_jsonl(self.settings.knowledge_file, (doc.to_dict() for doc in documents))
        fasta_count = write_fasta(self.settings.fasta_file, protein_records)
        write_summary(self.settings.summary_file, protein_records)

        vector_store = LocalVectorStore.build(
            documents,
            embedding_dim=self.settings.embedding_dim,
            kmer_size=self.settings.kmer_size,
        )
        vector_store.save(self.settings.index_file)

        return PipelineResult(
            interpro_hits=len(interpro_hits),
            accessions=len(accessions),
            uniprot_records=len(uniprot_records),
            protein_records=len(protein_records),
            documents=len(documents),
            fasta_records=fasta_count,
            index_path=str(self.settings.index_file),
        )

    def _extract_interpro(self, limit: int | None = None) -> list[InterProHit]:
        hits = []
        for hit in self.interpro_client.entry_hits(
            entry_accession=self.settings.interpro_entry,
            taxonomy_ids=self.settings.taxonomy_ids,
            source_db=self.settings.interpro_source_db,
            page_size=self.settings.interpro_page_size,
        ):
            hits.append(hit)
            if limit and len({item.accession for item in hits}) >= limit:
                break
        return hits

    def _extract_uniprot(self, accessions: list[str]) -> list[UniProtRecord]:
        if not accessions:
            return []
        return list(
            self.uniprot_client.records_by_accession(
                accessions,
                fields=self.settings.uniprot_fields,
                batch_size=self.settings.uniprot_batch_size,
                reviewed_only=True,
            )
        )

    def _write_accessions(self, accessions: list[str]) -> None:
        self.settings.accession_file.parent.mkdir(parents=True, exist_ok=True)
        self.settings.accession_file.write_text(
            "\n".join(accessions) + ("\n" if accessions else ""),
            encoding="utf-8",
        )


def records_from_file(path) -> list[ProteinRecord]:
    from funin_rag.etl.load.jsonl import read_jsonl

    return [ProteinRecord.from_dict(row) for row in read_jsonl(path)]
