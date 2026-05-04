"""Seed-audit authoring helpers.

These helpers intentionally support manual coding. They create blank templates and report
readiness, but they do not select papers or infer audit values.
"""

from __future__ import annotations

import csv
from dataclasses import asdict, dataclass
from io import StringIO
from pathlib import Path

from ceas.analysis.scoring import GateReport, score_audit_gates
from ceas.constants import AUDIT_COLUMNS
from ceas.schemas.audit_record import AuditRecord
from ceas.schemas.enums import ClaimType
from ceas.utils.io import write_text


@dataclass(frozen=True)
class SeedAuditSlot:
    """One required slot in the six-record seed audit."""

    slot_id: str
    bucket: str
    target_claim_types: tuple[str, ...]
    guidance: str

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-serializable slot."""

        return asdict(self)


SEED_AUDIT_SLOTS: tuple[SeedAuditSlot, ...] = (
    SeedAuditSlot(
        slot_id="seed_reasoning_1",
        bucket="reasoning_or_capability",
        target_claim_types=("reasoning", "planning", "general_capability"),
        guidance=(
            "Choose a central title, abstract, or introduction claim about reasoning or capability."
        ),
    ),
    SeedAuditSlot(
        slot_id="seed_reasoning_2",
        bucket="reasoning_or_capability",
        target_claim_types=("reasoning", "planning", "general_capability"),
        guidance="Use a different paper from the first reasoning/capability slot.",
    ),
    SeedAuditSlot(
        slot_id="seed_agent_1",
        bucket="agent_or_tool_use",
        target_claim_types=("agent_autonomy", "tool_use"),
        guidance="Choose a central claim about agents, tool use, autonomy, or task completion.",
    ),
    SeedAuditSlot(
        slot_id="seed_agent_2",
        bucket="agent_or_tool_use",
        target_claim_types=("agent_autonomy", "tool_use"),
        guidance="Use a different paper from the first agent/tool-use slot.",
    ),
    SeedAuditSlot(
        slot_id="seed_judge_1",
        bucket="llm_as_judge_or_evaluation",
        target_claim_types=("llm_judge_quality",),
        guidance="Choose a central claim about LLM-as-judge quality or evaluation validity.",
    ),
    SeedAuditSlot(
        slot_id="seed_judge_2",
        bucket="llm_as_judge_or_evaluation",
        target_claim_types=("llm_judge_quality",),
        guidance="Use a different paper from the first LLM-as-judge/evaluation slot.",
    ),
)

SEED_BUCKET_REQUIREMENTS: dict[str, int] = {
    "reasoning_or_capability": 2,
    "agent_or_tool_use": 2,
    "llm_as_judge_or_evaluation": 2,
}

CLAIM_TYPE_TO_SEED_BUCKET: dict[ClaimType, str] = {
    ClaimType.REASONING: "reasoning_or_capability",
    ClaimType.PLANNING: "reasoning_or_capability",
    ClaimType.GENERAL_CAPABILITY: "reasoning_or_capability",
    ClaimType.MULTIMODAL_CAPABILITY: "reasoning_or_capability",
    ClaimType.SCIENTIFIC_DISCOVERY: "reasoning_or_capability",
    ClaimType.AGENT_AUTONOMY: "agent_or_tool_use",
    ClaimType.TOOL_USE: "agent_or_tool_use",
    ClaimType.LLM_JUDGE_QUALITY: "llm_as_judge_or_evaluation",
}


@dataclass(frozen=True)
class SeedAuditReport:
    """Seed-audit-specific readiness report."""

    n_records: int
    bucket_counts: dict[str, int]
    bucket_requirements: dict[str, int]
    gate_report: GateReport
    missing_requirements: list[str]
    ready_for_go_no_go_review: bool

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-serializable report."""

        return {
            "n_records": self.n_records,
            "bucket_counts": self.bucket_counts,
            "bucket_requirements": self.bucket_requirements,
            "gate_report": self.gate_report.to_dict(),
            "missing_requirements": self.missing_requirements,
            "ready_for_go_no_go_review": self.ready_for_go_no_go_review,
        }


def seed_bucket_for_claim_type(claim_type: ClaimType) -> str | None:
    """Return the seed-audit bucket for a claim type, if it belongs to the MVP."""

    return CLAIM_TYPE_TO_SEED_BUCKET.get(claim_type)


def score_seed_audit(records: list[AuditRecord]) -> SeedAuditReport:
    """Score the six-record seed audit against the pre-specified MVP criteria."""

    bucket_counts = {bucket: 0 for bucket in SEED_BUCKET_REQUIREMENTS}
    for record in records:
        bucket = seed_bucket_for_claim_type(record.claim_type)
        if bucket is not None:
            bucket_counts[bucket] += 1

    gate_report = score_audit_gates(records)
    missing_requirements = _seed_missing_requirements(gate_report, bucket_counts)
    return SeedAuditReport(
        n_records=len(records),
        bucket_counts=bucket_counts,
        bucket_requirements=dict(SEED_BUCKET_REQUIREMENTS),
        gate_report=gate_report,
        missing_requirements=missing_requirements,
        ready_for_go_no_go_review=not missing_requirements,
    )


def render_seed_report_markdown(report: SeedAuditReport) -> str:
    """Render the seed audit report as Markdown."""

    lines = [
        "# Seed Audit Report",
        "",
        f"- Records coded: {report.n_records}",
        f"- Ready for go/no-go review: {report.ready_for_go_no_go_review}",
        "",
        "## Required Buckets",
        "",
        "| Bucket | Required | Coded |",
        "| --- | ---: | ---: |",
    ]
    for bucket, required in report.bucket_requirements.items():
        lines.append(f"| {bucket} | {required} | {report.bucket_counts[bucket]} |")

    lines.extend(
        [
            "",
            "## Gate Criteria",
            "",
            f"- At least 6 records: {report.gate_report.n_records >= 6}",
            (
                "- At least 4 partial/weak/unclear records: "
                f"{report.gate_report.n_partial_weak_unclear >= 4}"
            ),
            (
                "- At least 4 records lacking full non-claims: "
                f"{report.gate_report.n_lacking_full_non_claims >= 4}"
            ),
            f"- At least 3 scope-gap records: {report.gate_report.n_scope_gap >= 3}",
            "",
            "## Missing Requirements",
            "",
        ]
    )
    if report.missing_requirements:
        lines.extend(f"- {item}" for item in report.missing_requirements)
    else:
        lines.append("- None")
    lines.append("")
    return "\n".join(lines)


def render_seed_template_csv() -> str:
    """Render a six-row blank seed audit template matching the audit schema."""

    output = StringIO()
    writer = csv.DictWriter(output, fieldnames=list(AUDIT_COLUMNS), lineterminator="\n")
    writer.writeheader()
    for slot in SEED_AUDIT_SLOTS:
        row = {column: "" for column in AUDIT_COLUMNS}
        row["record_id"] = slot.slot_id
        row["notes"] = (
            f"Template slot: {slot.bucket}. Target claim_type values: "
            f"{', '.join(slot.target_claim_types)}. {slot.guidance}"
        )
        writer.writerow(row)
    return output.getvalue()


def write_seed_template_csv(path: Path) -> None:
    """Write the six-row blank seed audit template."""

    write_text(path, render_seed_template_csv())


def _seed_missing_requirements(gate_report: GateReport, bucket_counts: dict[str, int]) -> list[str]:
    missing: list[str] = []
    if gate_report.n_records < 6:
        missing.append(f"Code at least 6 seed records; found {gate_report.n_records}.")
    for bucket, required in SEED_BUCKET_REQUIREMENTS.items():
        found = bucket_counts[bucket]
        if found < required:
            missing.append(f"Code {required} {bucket} records; found {found}.")
    if gate_report.n_partial_weak_unclear < 4:
        missing.append(
            "At least 4 records should be partial, weak, or unclear for the seed "
            f"go/no-go criterion; found {gate_report.n_partial_weak_unclear}."
        )
    if gate_report.n_lacking_full_non_claims < 4:
        missing.append(
            "At least 4 records should lack full non-claims for the seed go/no-go "
            f"criterion; found {gate_report.n_lacking_full_non_claims}."
        )
    if gate_report.n_scope_gap < 3:
        missing.append(
            "At least 3 records should show a claim/evidence scope gap for the seed "
            f"go/no-go criterion; found {gate_report.n_scope_gap}."
        )
    return missing
