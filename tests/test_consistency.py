from pathlib import Path

from ceas.schemas.audit_record import AuditRecord
from ceas.validation.audit_validator import assert_audit_valid
from ceas.validation.consistency import check_audit_consistency


def test_consistency_warns_on_broad_claim_without_scope() -> None:
    records = assert_audit_valid(Path("tests/fixtures/tiny_audit_valid.csv"))
    payload = records[0].model_dump()
    payload["record_id"] = "scope_warning"
    payload["scope_stated"] = "no"
    payload["scope_text"] = None
    record = AuditRecord.model_validate(payload)

    warnings = check_audit_consistency([record])

    assert any(warning.field == "scope_stated" for warning in warnings)


def test_consistency_warns_on_terse_main_paper_rationale() -> None:
    records = assert_audit_valid(Path("tests/fixtures/tiny_audit_valid.csv"))
    payload = records[0].model_dump()
    payload["record_id"] = "rationale_warning"
    payload["alignment_rationale"] = "Too terse"
    payload["include_in_main_paper"] = True
    record = AuditRecord.model_validate(payload)

    warnings = check_audit_consistency([record])

    assert any(warning.field == "alignment_rationale" for warning in warnings)


def test_valid_fixture_still_can_emit_review_warnings() -> None:
    records = assert_audit_valid(Path("tests/fixtures/tiny_audit_valid.csv"))
    warnings = check_audit_consistency(records)

    assert all(warning.record_id for warning in warnings)
