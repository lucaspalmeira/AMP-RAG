from funin_rag.etl.transform.knowledge import combine_records, record_to_document
from funin_rag.schemas import InterProHit, UniProtRecord


def test_combine_records_keeps_only_reviewed_intersection():
    hits = [
        InterProHit(accession="P1", source_database="reviewed", interpro_accession="IPR001362"),
        InterProHit(accession="P2", source_database="reviewed", interpro_accession="IPR001362"),
    ]
    uniprot = [
        UniProtRecord(accession="P1", reviewed=True, sequence="ACDEFGHIK"),
        UniProtRecord(accession="P2", reviewed=False, sequence="ACDEFGHIK"),
        UniProtRecord(accession="P3", reviewed=True, sequence="ACDEFGHIK"),
    ]

    records = combine_records(hits, uniprot, "IPR001362")

    assert [record.accession for record in records] == ["P1"]
    assert records[0].reviewed is True
    assert records[0].descriptors["quality"]["length"] == 9


def test_record_to_document_contains_core_sources():
    record = combine_records(
        [InterProHit(accession="P1", interpro_accession="IPR001362")],
        [
            UniProtRecord(
                accession="P1",
                reviewed=True,
                protein_name="Inulinase",
                organism_name="Aspergillus test",
                sequence="ACDEFGHIK",
                ph_dependence="Optimum pH is 5.0",
            )
        ],
        "IPR001362",
    )[0]

    document = record_to_document(record)

    assert document.doc_id == "uniprot:P1"
    assert "Inulinase" in document.text
    assert "pH dependence" in document.text
    assert document.metadata["reviewed"] is True
