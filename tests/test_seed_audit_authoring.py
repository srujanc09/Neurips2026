import csv
from io import StringIO
from pathlib import Path

from ceas.authoring.seed_audit import (
    render_seed_report_markdown,
    render_seed_template_csv,
    score_seed_audit,
)
from ceas.constants import AUDIT_COLUMNS
from ceas.schemas.audit_record import AuditRecord
from ceas.validation.audit_validator import assert_audit_valid


def test_seed_template_csv_matches_audit_schema() -> None:
    rendered = render_seed_template_csv()
    reader = csv.DictReader(StringIO(rendered))
    rows = list(reader)

    assert reader.fieldnames == list(AUDIT_COLUMNS)
    assert len(rows) == 6
    assert rows[0]["record_id"] == "seed_reasoning_1"
    assert "reasoning_or_capability" in rows[0]["notes"]


def test_checked_in_seed_template_matches_renderer() -> None:
    template_path = Path("data/audit/audit_seed_template.csv")

    assert template_path.read_text(encoding="utf-8") == render_seed_template_csv()


def test_empty_seed_audit_reports_not_ready() -> None:
    report = score_seed_audit([])
    rendered = render_seed_report_markdown(report)

    assert report.ready_for_go_no_go_review is False
    assert report.n_records == 0
    assert "Code at least 6 seed records" in rendered


def test_partial_seed_audit_reports_missing_requirements() -> None:
    records = assert_audit_valid(Path("tests/fixtures/tiny_audit_valid.csv"))
    report = score_seed_audit(records)

    assert report.ready_for_go_no_go_review is False
    assert report.bucket_counts["reasoning_or_capability"] == 1
    assert report.bucket_counts["agent_or_tool_use"] == 1
    assert report.bucket_counts["llm_as_judge_or_evaluation"] == 1
    assert report.missing_requirements


def test_synthetic_complete_seed_audit_reports_ready() -> None:
    base_record = assert_audit_valid(Path("tests/fixtures/tiny_audit_valid.csv"))[0]
    claim_types = [
        "reasoning",
        "planning",
        "agent_autonomy",
        "tool_use",
        "llm_judge_quality",
        "llm_judge_quality",
    ]
    records = [
        _synthetic_seed_record(base_record, index=index, claim_type=claim_type)
        for index, claim_type in enumerate(claim_types)
    ]

    report = score_seed_audit(records)

    assert report.ready_for_go_no_go_review is True
    assert report.missing_requirements == []
    assert report.bucket_counts == {
        "reasoning_or_capability": 2,
        "agent_or_tool_use": 2,
        "llm_as_judge_or_evaluation": 2,
    }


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
