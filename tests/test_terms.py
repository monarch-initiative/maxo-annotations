from conftest import DATA

from maxoa.ontology import load_obographs
from maxoa.validate import check_duplicates, check_terms, read_table


def term_findings(path):
    terms, prefixes = load_obographs([DATA / "maxo-mini.json"])
    table = read_table(path)
    cls = "DiagnosticAnnotation" if "predicate_id" in table.columns else "TreatmentAnnotation"
    return check_terms(table, cls, terms, prefixes)


def test_loader():
    terms, prefixes = load_obographs([DATA / "maxo-mini.json"])
    assert prefixes == {"MAXO"}
    assert terms["MAXO:0000002"].obsolete
    assert terms["MAXO:0000002"].replaced_by == "MAXO:0000001"
    assert terms["MAXO:0000001"].label == "medical action"
    assert "HP:0000001" not in terms  # imported terms are ignored


def test_current_term(treatment_tsv):
    assert term_findings(treatment_tsv({})) == []


def test_unknown_id(treatment_tsv):
    [f] = term_findings(treatment_tsv({"maxo_id": "MAXO:9999999"}))
    assert (f.line, f.column, f.rule, f.severity) == (2, "maxo_id", "unknown-id", "error")


def test_obsolete_with_replacement(treatment_tsv):
    [f] = term_findings(treatment_tsv({"maxo_id": "MAXO:0000002", "maxo_name": "obsolete old action"}))
    assert (f.column, f.rule, f.severity) == ("maxo_id", "obsolete-id", "error")
    assert "replaced by MAXO:0000001" in f.message


def test_obsolete_without_replacement(treatment_tsv):
    [f] = term_findings(treatment_tsv({"maxo_id": "MAXO:0000003", "maxo_name": "obsolete action without replacement"}))
    assert f.rule == "obsolete-id"
    assert "no replacement" in f.message


def test_label_mismatch(treatment_tsv):
    [f] = term_findings(treatment_tsv({"maxo_name": "old label"}))
    assert (f.column, f.value, f.rule, f.severity) == ("maxo_name", "old label", "label-mismatch", "warning")
    assert "medical action" in f.message


def test_label_case_insensitive(treatment_tsv):
    assert term_findings(treatment_tsv({"maxo_name": "Medical Action"})) == []


def test_prefix_not_loaded_is_skipped(treatment_tsv, diagnostic_tsv):
    # MONDO and HP are not loaded: their ids and labels are not checked.
    assert term_findings(treatment_tsv({"disease_id": "MONDO:9999999", "hpo_id": "HP:9999999"})) == []
    assert term_findings(diagnostic_tsv({"hpo_label": "wrong"})) == []


def test_diagnostic_label_column(diagnostic_tsv):
    [f] = term_findings(diagnostic_tsv({"maxo_label": "nope"}))
    assert (f.line, f.column, f.rule) == (4, "maxo_label", "label-mismatch")


def test_duplicate_key(treatment_tsv):
    path = treatment_tsv({}, {"relation": "prevents"}, {"maxo_id": "MAXO:0000002"})
    [f] = check_duplicates(read_table(path), "TreatmentAnnotation")
    assert (f.line, f.rule, f.severity) == (3, "duplicate-key", "warning")
    assert "line 2" in f.message


def test_duplicate_key_diagnostic(diagnostic_tsv):
    path = diagnostic_tsv({}, {"creator_id": "ORCID:0000-0003-1502-5000"})
    [f] = check_duplicates(read_table(path), "DiagnosticAnnotation")
    assert (f.line, f.rule) == (5, "duplicate-key")
