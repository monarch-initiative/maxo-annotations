from pathlib import Path

import pytest

TREATMENT_HEADER = [
    "disease_id", "disease_name", "source_id", "maxo_id", "maxo_name", "hpo_id",
    "relation", "evidence", "extension_id", "extension_name", "comment", "other",
    "author", "last_updated", "created",
]
DIAGNOSTIC_HEADER = ["hpo_id", "hpo_label", "predicate_id", "maxo_id", "maxo_label", "creator_id"]

GOOD_TREATMENT = {
    "disease_id": "MONDO:0008854",
    "disease_name": "Bardet-Biedl syndrome 1",
    "source_id": "PMID:20301537",
    "maxo_id": "MAXO:0000001",
    "maxo_name": "medical action",
    "hpo_id": "HP:0000001",
    "relation": "treats",
    "evidence": "TAS",
    "author": "ORCID:0000-0001-7941-2961",
    "last_updated": "2023-01-31",
    "created": "2022-01-06",
}
GOOD_DIAGNOSTIC = {
    "hpo_id": "HP:0000001",
    "hpo_label": "All",
    "predicate_id": "is_observable_through",
    "maxo_id": "MAXO:0000001",
    "maxo_label": "medical action",
    "creator_id": "ORCID:0000-0002-0736-9199",
}

DATA = Path(__file__).resolve().parent / "data"


def row(header: list[str], values: dict[str, str]) -> str:
    return "\t".join(values.get(c, "") for c in header)


@pytest.fixture
def treatment_tsv(tmp_path):
    """Write a treatment file; each argument is a dict of overrides on GOOD_TREATMENT."""

    def make(*overrides: dict, name: str = "treat.tsv", eol: str = "\n") -> Path:
        lines = ["\t".join(TREATMENT_HEADER)]
        lines += [row(TREATMENT_HEADER, {**GOOD_TREATMENT, **o}) for o in overrides]
        path = tmp_path / name
        path.write_text(eol.join(lines) + eol, newline="")
        return path

    return make


@pytest.fixture
def diagnostic_tsv(tmp_path):
    def make(*overrides: dict, name: str = "diag.tsv") -> Path:
        lines = ["#description: test", "#version: 2025-05-31", "\t".join(DIAGNOSTIC_HEADER)]
        lines += [row(DIAGNOSTIC_HEADER, {**GOOD_DIAGNOSTIC, **o}) for o in overrides]
        path = tmp_path / name
        path.write_text("\n".join(lines) + "\n")
        return path

    return make
