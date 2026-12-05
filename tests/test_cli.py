import csv

from click.testing import CliRunner
from conftest import DATA

from maxoa.cli import cli

REPORT_HEADER = ["file", "line", "column", "value", "rule", "severity", "message"]


def run(*args):
    return CliRunner().invoke(cli, ["validate", *map(str, args)])


def test_errors_exit_1_and_write_report(treatment_tsv, tmp_path):
    out = tmp_path / "report.tsv"
    result = run(treatment_tsv({"relation": "unknown"}), "-o", out)
    assert result.exit_code == 1
    with open(out, newline="") as f:
        rows = list(csv.reader(f, delimiter="\t"))
    assert rows[0] == REPORT_HEADER
    assert rows[1][1:6] == ["2", "relation", "unknown", "enum", "error"]
    assert "enum" in result.stderr and "1 error" in result.stderr


def test_warnings_only_exit_0(treatment_tsv):
    path = treatment_tsv({"maxo_name": "old label"})
    result = run(path, "--ontology", DATA / "maxo-mini.json")
    assert result.exit_code == 0, result.output
    assert "label-mismatch" in result.stdout
    assert "0 errors, 1 warning" in result.stderr


def test_clean_file(treatment_tsv, diagnostic_tsv):
    result = run(treatment_tsv({}), diagnostic_tsv({}), "-O", DATA / "maxo-mini.json")
    assert result.exit_code == 0
    assert result.stdout.splitlines() == ["\t".join(REPORT_HEADER)]


def test_unknown_format_does_not_stop_other_files(tmp_path, treatment_tsv):
    bad = tmp_path / "x.tsv"
    bad.write_text("foo\tbar\n1\t2\n")
    result = run(bad, treatment_tsv({"created": "7/16/24"}))
    assert result.exit_code == 1
    assert "unknown-format" in result.stdout
    assert "created" in result.stdout
