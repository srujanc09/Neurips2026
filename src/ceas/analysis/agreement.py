"""Optional inter-coder agreement analysis."""

from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass

from ceas.schemas.audit_record import AuditRecord


@dataclass(frozen=True)
class Disagreement:
    """One coder disagreement on an alignment rating."""

    record_id: str
    coder_1_rating: str
    coder_2_rating: str


@dataclass(frozen=True)
class AgreementResult:
    """Agreement analysis result for optional second-coder fields."""

    available: bool
    n_coded: int
    percent_agreement: float | None
    cohen_kappa: float | None
    disagreements: list[Disagreement]
    message: str

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-serializable result."""

        payload = asdict(self)
        payload["disagreements"] = [asdict(item) for item in self.disagreements]
        return payload


def compute_alignment_agreement(records: list[AuditRecord]) -> AgreementResult:
    """Compute optional second-coder agreement for alignment ratings."""

    coded = [record for record in records if record.alignment_rating_coder_2 is not None]
    if not coded:
        return AgreementResult(
            available=False,
            n_coded=0,
            percent_agreement=None,
            cohen_kappa=None,
            disagreements=[],
            message="Second-coder alignment ratings are not available.",
        )

    disagreements: list[Disagreement] = []
    for record in coded:
        coder_2_rating = record.alignment_rating_coder_2
        if coder_2_rating is None:
            continue
        if record.alignment_rating != coder_2_rating:
            disagreements.append(
                Disagreement(
                    record_id=record.record_id,
                    coder_1_rating=record.alignment_rating.value,
                    coder_2_rating=coder_2_rating.value,
                )
            )
    agreements = len(coded) - len(disagreements)
    percent_agreement = agreements / len(coded)

    return AgreementResult(
        available=True,
        n_coded=len(coded),
        percent_agreement=percent_agreement,
        cohen_kappa=_cohen_kappa(coded),
        disagreements=disagreements,
        message=f"Computed agreement over {len(coded)} second-coded record(s).",
    )


def _cohen_kappa(records: list[AuditRecord]) -> float | None:
    if len(records) < 2:
        return None

    coder_1 = [record.alignment_rating.value for record in records]
    coder_2: list[str] = []
    for record in records:
        coder_2_rating = record.alignment_rating_coder_2
        if coder_2_rating is None:
            return None
        coder_2.append(coder_2_rating.value)
    if len(set(coder_1 + coder_2)) < 2:
        return None

    n_records = len(records)
    observed = sum(left == right for left, right in zip(coder_1, coder_2, strict=True)) / n_records
    left_counts = Counter(coder_1)
    right_counts = Counter(coder_2)
    categories = set(left_counts) | set(right_counts)
    expected = sum(
        (left_counts[category] / n_records) * (right_counts[category] / n_records)
        for category in categories
    )
    if expected == 1:
        return None
    return (observed - expected) / (1 - expected)
