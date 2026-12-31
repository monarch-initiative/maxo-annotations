"""Report unknown and obsolete ids and stale labels in annotation files.

    python src/maxoa/check_terms.py hp.obo data/maxo-annotations.tsv ...

Only ids with the prefix of the ontology (taken from the file name, hp.obo -> HP) are checked.
Exits 1 if an id is unknown or obsolete. Label mismatches are printed but do not fail.
"""

import sys
from pathlib import Path

from oaklib import get_adapter

LABEL_COLUMN = {"disease_id": "disease_name", "maxo_id": "maxo_name", "hpo_id": "hpo_label", "extension_id": "extension_name"}


def main(ontology: str, *files: str) -> int:
    prefix = Path(ontology).stem.upper() + ":"
    oi = get_adapter(f"simpleobo:{ontology}")
    failed = False
    for path in files:
        header = None
        for n, line in enumerate(open(path), start=1):
            if line.startswith("#"):
                continue
            cells = line.rstrip("\r\n").split("\t")
            if header is None:
                header = cells
                continue
            row = dict(zip(header, cells))
            for id_col, label_col in LABEL_COLUMN.items():
                curie = row.get(id_col, "")
                if not curie.startswith(prefix):
                    continue
                meta = oi.entity_metadata_map(curie)
                label = oi.label(curie)
                if label is None:
                    msg, failed = "unknown id", True
                elif True in meta.get("owl:deprecated", []):
                    msg, failed = f"obsolete, replaced by {meta.get('IAO:0100001', ['?'])[0]}", True
                elif row.get(label_col) and row[label_col].casefold() != label.casefold():
                    msg = f"label {row[label_col]!r}, current label {label!r}"
                else:
                    continue
                print(f"{path}:{n}\t{id_col}\t{curie}\t{msg}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
