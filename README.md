# maxo-annotations

Repository for Medical Action Ontology (MAxO) therapeutic annotations for rare diseases, sourced from manual curation and automated pipelines.

## Repository Structure

```
data/
  poet/
    annotations.tsv                    # Primary annotations from POET curation system
    maxo_diagnostic_annotations.tsv
  automaxo/
    maxo_<Disease>.tsv                # Per-disease automaxo curation source files
    automaxo-annotations.tsv         # Generated from automaxo source files
  maxo-annotations.tsv                # Final merged output (generated)

src/maxoa/                            # CLI package
scripts/
  update_obsolete_maxo_terms.py
```

## Annotation Format

All annotation files share the same TSV schema (15 columns):

| Column | Description |
|---|---|
| `disease_id` | MONDO identifier |
| `disease_name` | Disease label |
| `source_id` | PMID or URL |
| `maxo_id` | MAxO term identifier |
| `maxo_name` | MAxO term label |
| `hpo_id` | HPO term identifier |
| `relation` | `TREATS`, `PREVENTS`, etc. |
| `evidence` | Evidence code (e.g. `PCS`, `TAS`) |
| `extension_id` | Optional extension term ID |
| `extension_name` | Optional extension term label |
| `comment` | Free text comment |
| `other` | Additional notes |
| `author` | Curator ORCID |
| `last_updated` | Last update date |
| `created` | Creation date |

## Workflow

### 1. Pull fresh POET annotations

Replace `data/poet/annotations.tsv` with the latest export from the POET curation system.

### 2. Generate automaxo annotations

```bash
maxoa generate automaxo
```

Reads all `data/automaxo/*.tsv` files, deduplicates, and writes `data/automaxo/automaxo-annotations.tsv`. Also writes a per-disease summary to `am_summary.tsv`.

Options:
- `-a` / `--automaxo-dir` — override source directory (default: `data/automaxo/`)
- `-o` / `--out` — override summary output path
- `--dry-run` — check overlaps without writing

### 3. Merge

```bash
maxoa merge
```

Merges POET and automaxo annotations, deduplicating on `(disease_id, source_id, maxo_id, hpo_id)`. Reports overlaps. Writes `data/maxo-annotations.tsv`.

Custom output path:

```bash
maxoa merge path/to/output.tsv
```

### 4. Validate

```bash
curl -LO http://purl.obolibrary.org/obo/maxo.json
curl -LO http://purl.obolibrary.org/obo/hp.json
curl -LO http://purl.obolibrary.org/obo/mondo.json
maxoa validate -O maxo.json -O hp.json -O mondo.json -o report.tsv
```

Checks `data/maxo-annotations.tsv` and `data/poet/maxo_diagnostic_annotations.tsv` (or the files given as arguments) and writes one row per problem to `report.tsv` (`file, line, column, value, rule, severity, message`), with counts on stderr. Exits 1 if there are errors.

- Structure: every row is checked against the schema in `src/maxoa/schema/maxoa.yaml` (required columns, id patterns, `relation`/`evidence`/`predicate_id` values, ORCIDs, ISO dates).
- Terms: MAxO, HPO, Mondo (and CHEBI, if given) ids must exist and not be obsolete; the message names the replacement. Labels that differ from the current label are warnings. Ids are only checked for the ontologies passed with `-O`.
- Duplicates: rows with the same key as an earlier row are warnings.

The schema is LinkML. `src/maxoa/schema/maxoa.schema.json` is generated from it and is what `maxoa validate` uses, so other tools (e.g. the Rust `jsonschema` crate) can validate rows against the same rules. After editing the YAML, regenerate it:

```bash
gen-json-schema src/maxoa/schema/maxoa.yaml > src/maxoa/schema/maxoa.schema.json
```
