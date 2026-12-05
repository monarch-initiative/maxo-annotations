from conftest import TREATMENT_HEADER

from maxoa.validate import check_structure, detect_class, read_table


def findings_for(path):
    table = read_table(path)
    cls = detect_class(table.columns)
    found = list(table.findings)
    if cls:
        found += check_structure(table, cls)
    return [(f.line, f.column, f.rule, f.severity) for f in found]


def test_valid_treatment_row(treatment_tsv):
    assert findings_for(treatment_tsv({})) == []


def test_detect_class(treatment_tsv, diagnostic_tsv):
    assert detect_class(read_table(treatment_tsv({})).columns) == "TreatmentAnnotation"
    assert detect_class(read_table(diagnostic_tsv({})).columns) == "DiagnosticAnnotation"
    assert detect_class(["foo", "bar"]) is None


def test_unknown_relation(treatment_tsv):
    assert findings_for(treatment_tsv({}, {"relation": "unknown"})) == [(3, "relation", "enum", "error")]


def test_us_date(treatment_tsv):
    assert findings_for(treatment_tsv({"created": "7/16/24"})) == [(2, "created", "pattern", "error")]


def test_email_author(treatment_tsv):
    assert findings_for(treatment_tsv({"author": "someone@example.org"})) == [(2, "author", "pattern", "error")]


def test_empty_required_cell(treatment_tsv):
    assert findings_for(treatment_tsv({"disease_name": ""})) == [(2, "disease_name", "required", "error")]


def test_empty_optional_cell(treatment_tsv):
    assert findings_for(treatment_tsv({"last_updated": ""})) == []


def test_finding_has_value_and_message(treatment_tsv):
    table = read_table(treatment_tsv({"relation": "unknown"}))
    [f] = check_structure(table, "TreatmentAnnotation")
    assert f.value == "unknown"
    assert f.file.endswith("treat.tsv")
    assert "unknown" in f.message


def test_diagnostic_line_numbers_count_comments(diagnostic_tsv):
    path = diagnostic_tsv({}, {"creator_id": "0000-0002-0736-9199"})
    assert findings_for(path) == [(5, "creator_id", "pattern", "error")]


def test_crlf_and_trailing_blank_line(treatment_tsv):
    path = treatment_tsv({}, eol="\r\n")
    path.write_text(path.read_text(newline="") + "\r\n", newline="")
    assert findings_for(path) == []


def test_ragged_row(treatment_tsv):
    path = treatment_tsv({})
    path.write_text(path.read_text() + "MONDO:0008854\tonly two\n")
    assert findings_for(path) == [(3, "", "column-count", "error")]


def test_unknown_column_reported_once(tmp_path):
    from conftest import GOOD_TREATMENT, row

    header = TREATMENT_HEADER + ["surprise"]
    lines = ["\t".join(header)] + [row(header, {**GOOD_TREATMENT, "surprise": "x"})] * 3
    path = tmp_path / "t.tsv"
    path.write_text("\n".join(lines) + "\n")
    assert findings_for(path) == [(1, "surprise", "unknown-column", "error")]


def test_unknown_format(tmp_path):
    path = tmp_path / "x.tsv"
    path.write_text("foo\tbar\n1\t2\n")
    table = read_table(path)
    assert detect_class(table.columns) is None
