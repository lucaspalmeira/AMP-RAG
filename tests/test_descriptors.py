from funin_rag.etl.descriptors import amino_acid_percent, protein_descriptors


def test_amino_acid_percent_uses_sequence_length():
    values = amino_acid_percent("AACD")

    assert values["A"] == 0.5
    assert values["C"] == 0.25
    assert values["D"] == 0.25


def test_protein_descriptors_flags_ambiguous_residues():
    descriptors = protein_descriptors("ACDX")

    assert descriptors["quality"]["length"] == 4
    assert descriptors["quality"]["has_ambiguous_residues"] is True
    assert descriptors["quality"]["ambiguous_residues"] == ["X"]
