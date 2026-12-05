"""Minimal reader for OBO Graphs JSON (e.g. maxo.json, hp.json, mondo.json)."""

import json
import re
from dataclasses import dataclass
from pathlib import Path

OBO_PURL = "http://purl.obolibrary.org/obo/"
REPLACED_BY = {"http://purl.obolibrary.org/obo/IAO_0100001", "IAO:0100001"}
_OBO_IRI = re.compile(r"^http://purl\.obolibrary\.org/obo/([A-Za-z]+)_(\w+)$")


@dataclass(frozen=True)
class Term:
    id: str
    label: str
    obsolete: bool
    replaced_by: str | None


def to_curie(iri: str) -> str:
    m = _OBO_IRI.match(iri)
    return f"{m.group(1)}:{m.group(2)}" if m else iri


def _ontology_prefix(graph_id: str) -> str:
    """http://purl.obolibrary.org/obo/maxo.json -> MAXO"""
    stem = graph_id.rstrip("/").rsplit("/", 1)[-1].split(".", 1)[0]
    return stem.split("-", 1)[0].upper()


def load_obographs(paths: list[Path]) -> tuple[dict[str, Term], set[str]]:
    """Load the native terms of each ontology. Returns (terms by CURIE, loaded prefixes).

    Only nodes whose prefix matches the ontology's own prefix are kept, so imported
    terms (e.g. HP classes inside maxo.json) do not make a prefix count as loaded.
    """
    terms: dict[str, Term] = {}
    prefixes: set[str] = set()
    for path in paths:
        with open(path) as f:
            doc = json.load(f)
        for graph in doc.get("graphs", []):
            prefix = _ontology_prefix(graph.get("id", ""))
            prefixes.add(prefix)
            for node in graph.get("nodes", []):
                curie = to_curie(node.get("id", ""))
                if not curie.startswith(prefix + ":"):
                    continue
                meta = node.get("meta", {})
                replaced = next(
                    (to_curie(p["val"]) for p in meta.get("basicPropertyValues", []) if p.get("pred") in REPLACED_BY),
                    None,
                )
                terms[curie] = Term(curie, node.get("lbl", ""), bool(meta.get("deprecated")), replaced)
    return terms, prefixes
