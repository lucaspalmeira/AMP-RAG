from __future__ import annotations

from collections import Counter
from math import pow
from statistics import mean


VALID_AA = set("ACDEFGHIKLMNPQRSTVWY")

AA_MASS = {
    "A": 89.09,
    "C": 121.16,
    "D": 133.10,
    "E": 147.13,
    "F": 165.19,
    "G": 75.07,
    "H": 155.16,
    "I": 131.17,
    "K": 146.19,
    "L": 131.17,
    "M": 149.21,
    "N": 132.12,
    "P": 115.13,
    "Q": 146.15,
    "R": 174.20,
    "S": 105.09,
    "T": 119.12,
    "V": 117.15,
    "W": 204.23,
    "Y": 181.19,
}

KYTE_DOOLITTLE = {
    "A": 1.8,
    "C": 2.5,
    "D": -3.5,
    "E": -3.5,
    "F": 2.8,
    "G": -0.4,
    "H": -3.2,
    "I": 4.5,
    "K": -3.9,
    "L": 3.8,
    "M": 1.9,
    "N": -3.5,
    "P": -1.6,
    "Q": -3.5,
    "R": -4.5,
    "S": -0.8,
    "T": -0.7,
    "V": 4.2,
    "W": -0.9,
    "Y": -1.3,
}

PKA_POSITIVE = {"K": 10.5, "R": 12.4, "H": 6.0}
PKA_NEGATIVE = {"D": 3.9, "E": 4.1, "C": 8.3, "Y": 10.1}
N_TERM_PKA = 9.6
C_TERM_PKA = 2.4


def normalize_sequence(sequence: str | None) -> str:
    return "".join((sequence or "").upper().split())


def sequence_quality_flags(sequence: str | None) -> dict[str, object]:
    seq = normalize_sequence(sequence)
    invalid = sorted(set(seq) - VALID_AA)
    return {
        "length": len(seq),
        "ambiguous_residues": invalid,
        "has_ambiguous_residues": bool(invalid),
    }


def amino_acid_percent(sequence: str | None) -> dict[str, float]:
    seq = normalize_sequence(sequence)
    total = len(seq)
    if total == 0:
        return {aa: 0.0 for aa in sorted(VALID_AA)}
    counts = Counter(residue for residue in seq if residue in VALID_AA)
    return {aa: counts.get(aa, 0) / total for aa in sorted(VALID_AA)}


def molecular_weight(sequence: str | None) -> float | None:
    seq = normalize_sequence(sequence)
    residues = [AA_MASS[aa] for aa in seq if aa in AA_MASS]
    if not residues:
        return None
    water_loss = 18.015 * max(len(residues) - 1, 0)
    return round(sum(residues) - water_loss, 3)


def gravy(sequence: str | None) -> float | None:
    seq = normalize_sequence(sequence)
    values = [KYTE_DOOLITTLE[aa] for aa in seq if aa in KYTE_DOOLITTLE]
    if not values:
        return None
    return round(mean(values), 4)


def aromaticity(sequence: str | None) -> float | None:
    seq = normalize_sequence(sequence)
    if not seq:
        return None
    aromatic_count = sum(seq.count(aa) for aa in ("F", "W", "Y"))
    return round(aromatic_count / len(seq), 4)


def charge_at_ph(sequence: str | None, ph: float = 7.0) -> float | None:
    seq = normalize_sequence(sequence)
    if not seq:
        return None
    counts = Counter(aa for aa in seq if aa in VALID_AA)
    positive = 1 / (1 + pow(10, ph - N_TERM_PKA))
    negative = 1 / (1 + pow(10, C_TERM_PKA - ph))
    for aa, pka in PKA_POSITIVE.items():
        positive += counts[aa] / (1 + pow(10, ph - pka))
    for aa, pka in PKA_NEGATIVE.items():
        negative += counts[aa] / (1 + pow(10, pka - ph))
    return round(positive - negative, 4)


def protein_descriptors(sequence: str | None) -> dict[str, object]:
    quality = sequence_quality_flags(sequence)
    return {
        "quality": quality,
        "aa_percent": amino_acid_percent(sequence),
        "molecular_weight": molecular_weight(sequence),
        "charge_ph7": charge_at_ph(sequence, 7.0),
        "aromaticity": aromaticity(sequence),
        "gravy": gravy(sequence),
    }
