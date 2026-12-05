"""Validate MAxO annotation TSV files against the LinkML schema and current ontologies."""

import json
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from jsonschema.validators import validator_for

SCHEMA_FILE = Path(__file__).resolve().parent / "schema" / "maxoa.schema.json"

ERROR = "error"
WARNING = "warning"

# Columns that identify which class a file holds.
CLASS_MARKERS = {
    "TreatmentAnnotation": "disease_id",
    "DiagnosticAnnotation": "predicate_id",
}


@dataclass(frozen=True)
class Finding:
    file: str
    line: int
    column: str
    value: str
    rule: str
    severity: str
    message: str


@dataclass
class Table:
    path: Path
    header_line: int
    columns: list[str]
    rows: list[tuple[int, dict[str, str]]] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)


def read_table(path: Path) -> Table:
    """Read a TSV file, skipping '#' comment lines and blank lines.

    Rows whose field count differs from the header are reported and left out of `rows`.
    """
    table = None
    with open(path, newline="", encoding="utf-8-sig") as f:
        for lineno, raw in enumerate(f, start=1):
            line = raw.rstrip("\r\n")
            if not line.strip() or line.startswith("#"):
                continue
            cells = line.split("\t")
            if table is None:
                table = Table(path, lineno, [c.strip() for c in cells])
                continue
            if len(cells) != len(table.columns):
                table.findings.append(Finding(
                    str(path), lineno, "", "", "column-count", ERROR,
                    f"{len(cells)} fields, header has {len(table.columns)}",
                ))
                continue
            table.rows.append((lineno, {c: v.strip() for c, v in zip(table.columns, cells)}))
    return table or Table(path, 0, [])


def detect_class(columns: list[str]) -> str | None:
    for cls, marker in CLASS_MARKERS.items():
        if marker in columns:
            return cls
    return None


@lru_cache(maxsize=1)
def _schema() -> dict:
    return json.loads(SCHEMA_FILE.read_text())


@lru_cache(maxsize=None)
def _validator(cls: str):
    schema = _schema()
    root = {"$schema": schema["$schema"], "$defs": schema["$defs"], "$ref": f"#/$defs/{cls}"}
    return validator_for(root)(root)


def class_columns(cls: str) -> list[str]:
    return list(_schema()["$defs"][cls]["properties"])


def check_structure(table: Table, cls: str) -> list[Finding]:
    """Validate each row against the JSON Schema of `cls`. Empty cells count as absent."""
    known = set(class_columns(cls))
    findings = [
        Finding(str(table.path), table.header_line, c, "", "unknown-column", ERROR,
                f"column {c!r} is not in {cls}")
        for c in table.columns if c not in known
    ]
    validator = _validator(cls)
    for lineno, row in table.rows:
        instance = {k: v for k, v in row.items() if v and k in known}
        for err in validator.iter_errors(instance):
            if err.validator == "required":
                column = err.message.split("'")[1]
                value = ""
            else:
                column = str(err.path[0]) if err.path else ""
                value = row.get(column, "")
            findings.append(Finding(str(table.path), lineno, column, value, err.validator, ERROR, err.message))
    return findings
