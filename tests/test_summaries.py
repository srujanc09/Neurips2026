from pathlib import Path

from ceas.analysis.summaries import render_summary_markdown, summarize_audit
from ceas.validation.audit_validator import assert_audit_valid


def test_summary_counts_records_and_papers() -> None:
    records = assert_audit_valid(Path("tests/fixtures/tiny_audit_valid.csv"))
    summary = summarize_audit(records)

    assert summary.n_records == 4
    assert summary.n_papers == 4
    assert summary.by_alignment_rating["partial"] == 2
    assert summary.by_alignment_rating["weak"] == 1
    assert summary.by_alignment_rating["strong"] == 1


def test_summary_markdown_contains_counts() -> None:
    records = assert_audit_valid(Path("tests/fixtures/tiny_audit_valid.csv"))
    rendered = render_summary_markdown(summarize_audit(records))

    assert "Records: 4" in rendered
    assert "| weak | 1 |" in rendered
