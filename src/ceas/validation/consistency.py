"""Soft consistency warnings beyond hard schema validation."""

from __future__ import annotations

from dataclasses import dataclass

from ceas.schemas.audit_record import AuditRecord
from ceas.schemas.enums import AlignmentRating, ClaimStrength, TernaryCode, UncertaintyCode


@dataclass(frozen=True)
class ConsistencyWarning:
    """A soft warning for review by authors."""

    record_id: str
    message: str
    field: str | None = None


def check_audit_consistency(records: list[AuditRecord]) -> list[ConsistencyWarning]:
    """Return soft warnings for records that deserve author review."""

    warnings: list[ConsistencyWarning] = []

    for record in records:
        if record.claim_strength in {
            ClaimStrength.BROAD,
            ClaimStrength.SWEEPING,
        } and record.scope_stated in {TernaryCode.NO, TernaryCode.UNCLEAR}:
            warnings.append(
                ConsistencyWarning(
                    record_id=record.record_id,
                    field="scope_stated",
                    message="Broad or sweeping claim has no clear scope statement.",
                )
            )

        if (
            record.alignment_rating == AlignmentRating.WEAK
            and record.scope_stated == TernaryCode.YES
            and record.non_claims_stated == TernaryCode.YES
        ):
            warnings.append(
                ConsistencyWarning(
                    record_id=record.record_id,
                    field="alignment_rating",
                    message=(
                        "Weak alignment with full scope and non-claims needs a clear rationale."
                    ),
                )
            )

        if (
            record.uncertainty_reported in {UncertaintyCode.YES, UncertaintyCode.PARTIAL}
            and not record.uncertainty_text
        ):
            warnings.append(
                ConsistencyWarning(
                    record_id=record.record_id,
                    field="uncertainty_text",
                    message="Uncertainty is coded as present but uncertainty_text is empty.",
                )
            )

        if record.include_in_main_paper and len(record.alignment_rationale.strip()) < 40:
            warnings.append(
                ConsistencyWarning(
                    record_id=record.record_id,
                    field="alignment_rationale",
                    message="Main-paper record has a terse alignment rationale.",
                )
            )

    return warnings
