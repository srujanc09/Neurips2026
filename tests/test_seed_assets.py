import csv
from pathlib import Path

from ceas.authoring.seed_assets import build_seed_assets
from ceas.constants import AUDIT_COLUMNS
from ceas.schemas.audit_record import AuditRecord
from ceas.validation.audit_validator import assert_audit_valid


def test_build_seed_assets_empty_audit(tmp_path: Path) -> None:
    audit_path = tmp_path / "empty_seed.csv"
    _write_empty_audit(audit_path)

    report = build_seed_assets(
        audit_path=audit_path,
        output_dir=tmp_path,
    )

    assert report["n_records"] == 0
    assert report["seed_ready_for_go_no_go_review"] is False
    assert (tmp_path / "seed_audit_report.md").exists()
    assert (tmp_path / "tables" / "mini_audit_summary.md").exists()
    assert (tmp_path / "figures" / "alignment_counts.png").exists()


def test_build_seed_assets_synthetic_ready_audit(tmp_path: Path) -> None:
    audit_path = tmp_path / "synthetic_seed.csv"
    records = _synthetic_ready_seed_records()
    _write_records(audit_path, records)

    report = build_seed_assets(audit_path=audit_path, output_dir=tmp_path / "outputs")

    assert report["n_records"] == 6
    assert report["seed_ready_for_go_no_go_review"] is True
    assert report["seed_missing_requirements"] == []
    assert (tmp_path / "outputs" / "seed_audit_report.json").exists()


def _synthetic_ready_seed_records() -> list[AuditRecord]:
    base_record = assert_audit_valid(Path("tests/fixtures/tiny_audit_valid.csv"))[0]
    claim_types = [
        "reasoning",
        "planning",
        "agent_autonomy",
        "tool_use",
        "llm_judge_quality",
        "llm_judge_quality",
    ]
    return [
        _synthetic_seed_record(base_record, index=index, claim_type=claim_type)
        for index, claim_type in enumerate(claim_types)
    ]


def _synthetic_seed_record(base_record: AuditRecord, index: int, claim_type: str) -> AuditRecord:
    payload = base_record.model_dump()
    payload["record_id"] = f"synthetic_seed_{index}"
    payload["paper_id"] = f"synthetic_paper_{index}"
    payload["title"] = f"Synthetic Seed Paper {index}"
    payload["claim_type"] = claim_type
    payload["claim_strength"] = "broad"
    payload["scope_stated"] = "partial"
    payload["scope_text"] = "Synthetic benchmark setting under reported prompts."
    payload["non_claims_stated"] = "no"
    payload["non_claims_text"] = None
    payload["alignment_rating"] = "weak"
    payload["alignment_rationale"] = (
        "Synthetic test record where the central claim is broader than the evaluated "
        "benchmark scope."
    )
    payload["include_in_main_paper"] = True
    return AuditRecord.model_validate(payload)


def _write_records(path: Path, records: list[AuditRecord]) -> None:
    fieldnames = list(records[0].model_dump(mode="json").keys())
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for record in records:
            writer.writerow(record.model_dump(mode="json"))


def _write_empty_audit(path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(AUDIT_COLUMNS))
        writer.writeheader()
