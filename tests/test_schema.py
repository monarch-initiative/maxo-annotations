import csv
import json
from pathlib import Path

import pytest

SCHEMA_DIR = Path(__file__).resolve().parent.parent / "src" / "maxoa" / "schema"
REPO_ROOT = SCHEMA_DIR.parent.parent.parent


def test_json_schema_up_to_date():
    gen = pytest.importorskip("linkml.generators.jsonschemagen")
    generated = json.loads(gen.JsonSchemaGenerator(str(SCHEMA_DIR / "maxoa.yaml")).serialize())
    committed = json.loads((SCHEMA_DIR / "maxoa.schema.json").read_text())
    assert generated["$defs"] == committed["$defs"], (
        "maxoa.schema.json is stale: run "
        "gen-json-schema src/maxoa/schema/maxoa.yaml > src/maxoa/schema/maxoa.schema.json"
    )


def test_relation_enum_matches_relations_csv():
    with open(REPO_ROOT / "docs" / "_static" / "relations.csv", newline="") as f:
        documented = {row["Relation"] for row in csv.DictReader(f)}
    schema = json.loads((SCHEMA_DIR / "maxoa.schema.json").read_text())
    assert set(schema["$defs"]["RelationEnum"]["enum"]) == documented


def test_classes_are_closed():
    defs = json.loads((SCHEMA_DIR / "maxoa.schema.json").read_text())["$defs"]
    for cls in ("TreatmentAnnotation", "DiagnosticAnnotation"):
        assert defs[cls]["additionalProperties"] is False
