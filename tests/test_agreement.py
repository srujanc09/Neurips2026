from pathlib import Path

from ceas.analysis.agreement import compute_alignment_agreement
from ceas.schemas.audit_record import AuditRecord
from ceas.validation.audit_validator import assert_audit_valid


def test_agreement_not_available_without_second_coder() -> None:
    records = assert_audit_valid(Path("tests/fixtures/tiny_audit_valid.csv"))
    result = compute_alignment_agreement(records)

    assert result.available is False
    assert result.n_coded == 0
    assert result.percent_agreement is None
    assert result.cohen_kappa is None


def test_agreement_computes_percent_and_disagreements() -> None:
    base_records = assert_audit_valid(Path("tests/fixtures/tiny_audit_valid.csv"))
    synthetic_records: list[AuditRecord] = []
    coder_2_ratings = ["partial", "partial", "partial", "strong"]

    for record, coder_2_rating in zip(base_records, coder_2_ratings, strict=True):
        payload = record.model_dump()
        payload["coder_2"] = "second"
        payload["alignment_rating_coder_2"] = coder_2_rating
        synthetic_records.append(AuditRecord.model_validate(payload))

    result = compute_alignment_agreement(synthetic_records)

    assert result.available is True
    assert result.n_coded == 4
    assert result.percent_agreement == 0.75
    assert result.cohen_kappa is not None
    assert len(result.disagreements) == 1
    assert result.disagreements[0].record_id == "r2"
