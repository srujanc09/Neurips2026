import pytest
from pydantic import ValidationError

from ceas.schemas.audit_record import AuditRecord


def valid_record_payload() -> dict[str, object]:
    return {
        "record_id": "r1",
        "paper_id": "p1",
        "title": "Example Reasoning Paper",
        "authors": "A. Author",
        "year": 2025,
        "venue_or_source": "ExampleConf",
        "paper_type": "conference_paper",
        "url_or_doi": "https://example.com",
        "claim_text": "Model improves reasoning",
        "claim_location": "abstract",
        "claim_type": "reasoning",
        "claim_strength": "broad",
        "evidence_text": "Outperforms baseline on math benchmark",
        "evidence_type": "benchmark_score",
        "benchmark_or_eval_name": "MathBench",
        "scope_stated": "partial",
        "scope_text": "Math QA under benchmark prompts",
        "non_claims_stated": "no",
        "non_claims_text": None,
        "uncertainty_reported": "no",
        "uncertainty_text": None,
        "limitations_linked_to_claim": "partial",
        "alignment_rating": "partial",
        "alignment_rationale": "Evidence supports a narrower benchmark-specific claim",
        "coder": "alice",
        "coding_date": "2026-04-26",
        "include_in_main_paper": True,
        "notes": None,
    }


def test_audit_record_validates_complete_record() -> None:
    record = AuditRecord.model_validate(valid_record_payload())
    assert record.record_id == "r1"
    assert record.claim_type.value == "reasoning"


def test_invalid_enum_fails() -> None:
    payload = valid_record_payload()
    payload["claim_type"] = "not_a_claim_type"

    with pytest.raises(ValidationError):
        AuditRecord.model_validate(payload)


def test_missing_required_field_fails() -> None:
    payload = valid_record_payload()
    payload["claim_text"] = ""

    with pytest.raises(ValidationError):
        AuditRecord.model_validate(payload)


def test_scope_text_required_when_scope_present() -> None:
    payload = valid_record_payload()
    payload["scope_stated"] = "yes"
    payload["scope_text"] = None

    with pytest.raises(ValidationError, match="scope_text is required"):
        AuditRecord.model_validate(payload)


def test_non_claims_text_required_when_present() -> None:
    payload = valid_record_payload()
    payload["non_claims_stated"] = "partial"
    payload["non_claims_text"] = None

    with pytest.raises(ValidationError, match="non_claims_text is required"):
        AuditRecord.model_validate(payload)
