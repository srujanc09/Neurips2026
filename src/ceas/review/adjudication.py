"""Author adjudication workflow for provisional audit records."""

from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass
from datetime import date
from enum import StrEnum
from pathlib import Path
from typing import cast

import pandas as pd
from pydantic import BaseModel, Field, ValidationError, field_validator

from ceas.constants import DEFAULT_ADJUDICATION_PATH, DEFAULT_AUDIT_PATH, DEFAULT_OUTPUT_DIR
from ceas.schemas.audit_record import AuditRecord
from ceas.utils.io import write_json, write_text
from ceas.validation.audit_validator import assert_audit_valid

ADJUDICATION_COLUMNS: tuple[str, ...] = (
    "record_id",
    "verification_status",
    "claim_verified",
    "evidence_verified",
    "scope_verified",
    "non_claims_verified",
    "citation_verified",
    "approved_for_main_paper",
    "reviewer",
    "review_date",
    "review_notes",
)


class VerificationStatus(StrEnum):
    """Allowed author verification states."""

    PENDING = "pending"
    APPROVED = "approved"
    REVISE = "revise"
    EXCLUDE = "exclude"


class AdjudicationRecord(BaseModel):
    """One human review/adjudication row for an audit record."""

    record_id: str = Field(min_length=1)
    verification_status: VerificationStatus = VerificationStatus.PENDING
    claim_verified: bool = False
    evidence_verified: bool = False
    scope_verified: bool = False
    non_claims_verified: bool = False
    citation_verified: bool = False
    approved_for_main_paper: bool = False
    reviewer: str | None = None
    review_date: date | None = None
    review_notes: str | None = None

    @field_validator("reviewer")
    @classmethod
    def reviewer_not_blank(cls, value: str | None) -> str | None:
        if value is not None and not value.strip():
            return None
        return value


@dataclass(frozen=True)
class AdjudicationReport:
    """Summary of author adjudication state."""

    n_audit_records: int
    n_adjudication_records: int
    status_counts: dict[str, int]
    approved_for_main_paper: int
    pending_record_ids: list[str]
    missing_adjudication_record_ids: list[str]
    unknown_adjudication_record_ids: list[str]
    invalid_approval_record_ids: list[str]
    final_freeze_ready: bool

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-serializable report."""

        return asdict(self)


def render_adjudication_template(records: list[AuditRecord]) -> str:
    """Render a pending adjudication CSV template for audit records."""

    frame = pd.DataFrame(
        [
            {
                "record_id": record.record_id,
                "verification_status": VerificationStatus.PENDING.value,
                "claim_verified": False,
                "evidence_verified": False,
                "scope_verified": False,
                "non_claims_verified": False,
                "citation_verified": False,
                "approved_for_main_paper": False,
                "reviewer": "",
                "review_date": "",
                "review_notes": "Pending human author review.",
            }
            for record in records
        ],
        columns=list(ADJUDICATION_COLUMNS),
    )
    return cast(str, frame.to_csv(index=False))


def write_adjudication_template(path: Path, records: list[AuditRecord]) -> None:
    """Write a pending adjudication template."""

    write_text(path, render_adjudication_template(records))


def load_adjudication_records(
    path: Path,
) -> tuple[list[AdjudicationRecord], list[dict[str, object]]]:
    """Load adjudication records, returning row-level validation errors."""

    if not path.exists():
        return [], []

    df = pd.read_csv(path)
    records: list[AdjudicationRecord] = []
    errors: list[dict[str, object]] = []
    for idx, row in df.iterrows():
        payload = row.where(pd.notna(row), None).to_dict()
        try:
            records.append(AdjudicationRecord.model_validate(payload))
        except ValidationError as exc:
            errors.append(
                {
                    "row_index": int(idx),
                    "record_id": payload.get("record_id"),
                    "errors": exc.errors(),
                }
            )
    return records, errors


def build_adjudication_report(
    audit_records: list[AuditRecord],
    adjudication_records: list[AdjudicationRecord],
) -> AdjudicationReport:
    """Build an adjudication report from audit and review records."""

    audit_ids = {record.record_id for record in audit_records}
    adjudication_by_id = {record.record_id: record for record in adjudication_records}
    unknown_ids = sorted(set(adjudication_by_id) - audit_ids)
    missing_ids = sorted(audit_ids - set(adjudication_by_id))

    effective_records = [
        adjudication_by_id.get(record.record_id, _pending_record(record.record_id))
        for record in audit_records
    ]
    invalid_approval_ids = sorted(
        record.record_id for record in effective_records if _approval_is_invalid(record)
    )
    pending_ids = sorted(
        record.record_id
        for record in effective_records
        if record.verification_status == VerificationStatus.PENDING
    )
    status_counts = {
        key: Counter(record.verification_status.value for record in effective_records)[key]
        for key in sorted(status.value for status in VerificationStatus)
    }
    approved_count = sum(record.approved_for_main_paper for record in effective_records)
    final_freeze_ready = (
        not missing_ids
        and not unknown_ids
        and not invalid_approval_ids
        and not pending_ids
        and all(
            record.verification_status in {VerificationStatus.APPROVED, VerificationStatus.EXCLUDE}
            for record in effective_records
        )
    )

    return AdjudicationReport(
        n_audit_records=len(audit_records),
        n_adjudication_records=len(adjudication_records),
        status_counts=status_counts,
        approved_for_main_paper=approved_count,
        pending_record_ids=pending_ids,
        missing_adjudication_record_ids=missing_ids,
        unknown_adjudication_record_ids=unknown_ids,
        invalid_approval_record_ids=invalid_approval_ids,
        final_freeze_ready=final_freeze_ready,
    )


def assert_no_unknown_adjudication_ids(report: AdjudicationReport) -> None:
    """Raise when the adjudication file references records absent from the audit."""

    if report.unknown_adjudication_record_ids:
        unknown_ids = ", ".join(report.unknown_adjudication_record_ids)
        raise ValueError(f"Adjudication file contains unknown record_id value(s): {unknown_ids}")


def render_adjudication_report_markdown(report: AdjudicationReport) -> str:
    """Render adjudication status as Markdown."""

    lines = [
        "# Adjudication Report",
        "",
        f"- Audit records: {report.n_audit_records}",
        f"- Adjudication records: {report.n_adjudication_records}",
        f"- Approved for main paper: {report.approved_for_main_paper}",
        f"- Final freeze ready: {report.final_freeze_ready}",
        "",
        "## Status Counts",
        "",
        "| Status | Count |",
        "| --- | ---: |",
    ]
    lines.extend(f"| {key} | {value} |" for key, value in report.status_counts.items())
    lines.extend(
        [
            "",
            _render_id_section("Pending Records", report.pending_record_ids),
            "",
            _render_id_section("Missing Adjudication Rows", report.missing_adjudication_record_ids),
            "",
            _render_id_section("Unknown Adjudication Rows", report.unknown_adjudication_record_ids),
            "",
            _render_id_section("Invalid Approval Rows", report.invalid_approval_record_ids),
            "",
        ]
    )
    return "\n".join(lines)


def write_adjudication_outputs(
    audit_path: Path = DEFAULT_AUDIT_PATH,
    adjudication_path: Path = DEFAULT_ADJUDICATION_PATH,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    write_template: bool = False,
) -> AdjudicationReport:
    """Validate audit/adjudication state and write report outputs."""

    audit_records = assert_audit_valid(audit_path)
    if write_template or not adjudication_path.exists():
        write_adjudication_template(adjudication_path, audit_records)
    adjudication_records, errors = load_adjudication_records(adjudication_path)
    if errors:
        raise ValueError(
            f"Adjudication validation failed with {len(errors)} row error(s): {errors}"
        )
    report = build_adjudication_report(audit_records, adjudication_records)
    assert_no_unknown_adjudication_ids(report)
    write_json(output_dir / "adjudication_report.json", report.to_dict())
    write_text(output_dir / "adjudication_report.md", render_adjudication_report_markdown(report))
    return report


def _pending_record(record_id: str) -> AdjudicationRecord:
    return AdjudicationRecord(record_id=record_id)


def _approval_is_invalid(record: AdjudicationRecord) -> bool:
    if not record.approved_for_main_paper:
        return False
    return not (
        record.verification_status == VerificationStatus.APPROVED
        and record.claim_verified
        and record.evidence_verified
        and record.scope_verified
        and record.non_claims_verified
        and record.citation_verified
        and record.reviewer
        and record.review_date
    )


def _render_id_section(title: str, record_ids: list[str]) -> str:
    lines = [f"## {title}", ""]
    if record_ids:
        lines.extend(f"- {record_id}" for record_id in record_ids)
    else:
        lines.append("- None")
    return "\n".join(lines)
