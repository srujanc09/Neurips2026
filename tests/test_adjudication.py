import csv
from io import StringIO
from pathlib import Path

import pytest

from ceas.review.adjudication import (
    ADJUDICATION_COLUMNS,
    AdjudicationRecord,
    assert_no_unknown_adjudication_ids,
    build_adjudication_report,
    load_adjudication_records,
    render_adjudication_template,
    write_adjudication_outputs,
)
from ceas.validation.audit_validator import assert_audit_valid


def _audit_records():
    return assert_audit_valid(Path("tests/fixtures/tiny_audit_valid.csv"))


def test_missing_adjudication_file_reports_all_records_pending(tmp_path: Path) -> None:
    records, errors = load_adjudication_records(tmp_path / "missing.csv")
    report = build_adjudication_report(_audit_records(), records)

    assert errors == []
    assert report.n_adjudication_records == 0
    assert report.status_counts["pending"] == 4
    assert len(report.pending_record_ids) == 4
    assert len(report.missing_adjudication_record_ids) == 4
    assert report.final_freeze_ready is False


def test_status_counts_include_approved_revise_and_exclude() -> None:
    audit_records = _audit_records()
    adjudication_records = [
        AdjudicationRecord(
            record_id=audit_records[0].record_id,
            verification_status="approved",
            claim_verified=True,
            evidence_verified=True,
            scope_verified=True,
            non_claims_verified=True,
            citation_verified=True,
            approved_for_main_paper=True,
            reviewer="alice",
            review_date="2026-04-27",
        ),
        AdjudicationRecord(record_id=audit_records[1].record_id, verification_status="revise"),
        AdjudicationRecord(record_id=audit_records[2].record_id, verification_status="exclude"),
    ]

    report = build_adjudication_report(audit_records, adjudication_records)

    assert report.status_counts["approved"] == 1
    assert report.status_counts["revise"] == 1
    assert report.status_counts["exclude"] == 1
    assert report.status_counts["pending"] == 1
    assert report.approved_for_main_paper == 1
    assert report.final_freeze_ready is False


def test_approved_for_main_paper_requires_all_verification_fields() -> None:
    audit_records = _audit_records()
    record_id = audit_records[0].record_id
    adjudication_records = [
        AdjudicationRecord(
            record_id=record_id,
            verification_status="approved",
            claim_verified=True,
            evidence_verified=True,
            scope_verified=True,
            non_claims_verified=True,
            citation_verified=False,
            approved_for_main_paper=True,
            reviewer="alice",
            review_date="2026-04-27",
        )
    ]

    report = build_adjudication_report(audit_records, adjudication_records)

    assert report.invalid_approval_record_ids == [record_id]
    assert report.final_freeze_ready is False


def test_unknown_record_id_fails_clearly() -> None:
    report = build_adjudication_report(
        _audit_records(),
        [AdjudicationRecord(record_id="unknown_record", verification_status="pending")],
    )

    assert report.unknown_adjudication_record_ids == ["unknown_record"]
    with pytest.raises(ValueError, match="unknown record_id"):
        assert_no_unknown_adjudication_ids(report)


def test_render_adjudication_template_uses_expected_columns() -> None:
    rendered = render_adjudication_template(_audit_records())
    rows = list(csv.DictReader(StringIO(rendered)))

    assert rows
    assert list(rows[0]) == list(ADJUDICATION_COLUMNS)
    assert {row["verification_status"] for row in rows} == {"pending"}


def test_write_adjudication_outputs_writes_template_and_reports(tmp_path: Path) -> None:
    audit_path = Path("tests/fixtures/tiny_audit_valid.csv")
    adjudication_path = tmp_path / "audit_adjudication.csv"
    output_dir = tmp_path / "outputs"

    report = write_adjudication_outputs(
        audit_path=audit_path,
        adjudication_path=adjudication_path,
        output_dir=output_dir,
    )

    assert report.status_counts["pending"] == 4
    assert adjudication_path.exists()
    assert (output_dir / "adjudication_report.json").exists()
    assert (output_dir / "adjudication_report.md").exists()
