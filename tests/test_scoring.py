from pathlib import Path

from ceas.analysis.scoring import render_gate_report_markdown, score_audit_gates
from ceas.schemas.audit_record import AuditRecord
from ceas.validation.audit_validator import assert_audit_valid


def test_gate_report_counts_tiny_fixture() -> None:
    records = assert_audit_valid(Path("tests/fixtures/tiny_audit_valid.csv"))
    report = score_audit_gates(records)

    assert report.n_records == 4
    assert report.n_claim_types == 4
    assert report.n_partial_weak_unclear == 3
    assert report.seed_gate_passed is False
    assert report.main_gate_passed is False


def test_seed_gate_can_pass_with_synthetic_records() -> None:
    base_records = assert_audit_valid(Path("tests/fixtures/tiny_audit_valid.csv"))
    records: list[AuditRecord] = list(base_records)
    for index in range(2):
        payload = base_records[index].model_dump()
        payload["record_id"] = f"synthetic_{index}"
        payload["paper_id"] = f"synthetic_paper_{index}"
        payload["non_claims_stated"] = "no"
        payload["non_claims_text"] = None
        payload["scope_stated"] = "partial"
        payload["scope_text"] = "Synthetic scoped benchmark setting."
        payload["alignment_rating"] = "weak"
        records.append(AuditRecord.model_validate(payload))

    report = score_audit_gates(records)

    assert report.seed_gate_passed is True


def test_gate_report_markdown_renders() -> None:
    report = score_audit_gates([])
    rendered = render_gate_report_markdown(report)

    assert "Seed gate passed: False" in rendered
