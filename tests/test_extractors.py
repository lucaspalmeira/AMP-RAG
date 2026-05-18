from funin_rag.etl.extract.interpro import parse_interpro_hit
from funin_rag.etl.extract.uniprot import build_accession_query, parse_uniprot_row


def test_parse_interpro_hit_extracts_metadata():
    hit = parse_interpro_hit(
        {
            "metadata": {
                "accession": "P12345",
                "source_database": "reviewed",
                "name": "GH32 enzyme",
                "source_organism": {"taxId": 4751, "scientificName": "Fungus test"},
                "length": 512,
            },
            "entries": [
                {
                    "accession": "IPR001362",
                    "entry_protein_locations": [{"fragments": [{"start": 10, "end": 90}]}],
                }
            ],
        }
    )

    assert hit.accession == "P12345"
    assert hit.source_database == "reviewed"
    assert hit.taxonomy_id == "4751"
    assert hit.interpro_accession == "IPR001362"


def test_build_accession_query_keeps_reviewed_filter():
    query = build_accession_query(["P12345", "Q99999"], reviewed_only=True)

    assert "accession:P12345" in query
    assert "accession:Q99999" in query
    assert "reviewed:true" in query


def test_parse_uniprot_row_reviewed_record():
    record = parse_uniprot_row(
        {
            "Entry": "P12345",
            "Reviewed": "reviewed",
            "Entry Name": "GH32_TEST",
            "Protein names": "Beta-fructofuranosidase",
            "Gene Names": "sacA invA",
            "Organism": "Bacterium test",
            "Organism (ID)": "2",
            "Length": "500",
            "Sequence": "ACDEFGHIK",
            "EC number": "3.2.1.26; 3.2.1.80",
            "InterPro": "IPR001362",
            "CAZy": "GH32",
        }
    )

    assert record.reviewed is True
    assert record.accession == "P12345"
    assert record.ec_numbers == ["3.2.1.26", "3.2.1.80"]
    assert record.cazy_ids == ["GH32"]
