"""Go/no-go gate scoring for the research workflow."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from ceas.schemas.audit_record import AuditRecord
from ceas.schemas.enums import AlignmentRating, ClaimLocation, TernaryCode


@dataclass(frozen=True)
class GateReport:
    """Readiness checks for the seed and main audit gates."""

    n_records: int
    n_claim_types: int
    n_partial_weak_unclear: int
    n_lacking_full_non_claims: int
    n_scope_gap: int
    n_title_abstract_intro: int
    n_full_rationales: int
    seed_gate_passed: bool
    main_gate_passed: bool

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-serializable report."""

        return asdict(self)


def score_audit_gates(records: list[AuditRecord]) -> GateReport:
    """Score the pre-specified seed and main audit readiness gates."""

    n_partial_weak_unclear = sum(
        record.alignment_rating
        in {AlignmentRating.PARTIAL, AlignmentRating.WEAK, AlignmentRating.UNCLEAR}
        for record in records
    )
    n_lacking_full_non_claims = sum(
        record.non_claims_stated in {TernaryCode.NO, TernaryCode.PARTIAL, TernaryCode.UNCLEAR}
        for record in records
    )
    n_scope_gap = sum(
        record.alignment_rating in {AlignmentRating.PARTIAL, AlignmentRating.WEAK}
        and record.scope_stated in {TernaryCode.NO, TernaryCode.PARTIAL, TernaryCode.UNCLEAR}
        for record in records
    )
    n_title_abstract_intro = sum(
        record.claim_location
        in {ClaimLocation.TITLE, ClaimLocation.ABSTRACT, ClaimLocation.INTRODUCTION}
        for record in records
    )
    n_full_rationales = sum(len(record.alignment_rationale.strip()) >= 40 for record in records)
    n_claim_types = len({record.claim_type for record in records})

    return GateReport(
        n_records=len(records),
        n_claim_types=n_claim_types,
        n_partial_weak_unclear=n_partial_weak_unclear,
        n_lacking_full_non_claims=n_lacking_full_non_claims,
        n_scope_gap=n_scope_gap,
        n_title_abstract_intro=n_title_abstract_intro,
        n_full_rationales=n_full_rationales,
        seed_gate_passed=(
            len(records) >= 6
            and n_partial_weak_unclear >= 4
            and n_lacking_full_non_claims >= 4
            and n_scope_gap >= 3
        ),
        main_gate_passed=(
            len(records) >= 12
            and n_claim_types >= 5
            and n_title_abstract_intro >= 8
            and n_full_rationales >= 8
        ),
    )


def render_gate_report_markdown(report: GateReport) -> str:
    """Render gate scoring as Markdown."""

    return "\n".join(
        [
            "# Audit Gate Report",
            "",
            f"- Records: {report.n_records}",
            f"- Claim types: {report.n_claim_types}",
            f"- Partial/weak/unclear records: {report.n_partial_weak_unclear}",
            f"- Records lacking full non-claims: {report.n_lacking_full_non_claims}",
            f"- Claim/evidence scope-gap records: {report.n_scope_gap}",
            f"- Title/abstract/introduction records: {report.n_title_abstract_intro}",
            f"- Full rationales: {report.n_full_rationales}",
            f"- Seed gate passed: {report.seed_gate_passed}",
            f"- Main gate passed: {report.main_gate_passed}",
            "",
        ]
    )
