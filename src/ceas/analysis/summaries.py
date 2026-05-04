"""Summary statistics for validated audit records."""

from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass

from ceas.schemas.audit_record import AuditRecord


@dataclass(frozen=True)
class AuditSummary:
    n_records: int
    n_papers: int
    by_claim_type: dict[str, int]
    by_alignment_rating: dict[str, int]
    scope_stated_counts: dict[str, int]
    non_claims_stated_counts: dict[str, int]
    uncertainty_reported_counts: dict[str, int]

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-serializable summary."""

        return asdict(self)


def _sorted_counts(counter: Counter[str]) -> dict[str, int]:
    return {key: counter[key] for key in sorted(counter)}


def summarize_audit(records: list[AuditRecord]) -> AuditSummary:
    """Compute deterministic summary counts for audit records."""

    return AuditSummary(
        n_records=len(records),
        n_papers=len({record.paper_id for record in records}),
        by_claim_type=_sorted_counts(Counter(record.claim_type.value for record in records)),
        by_alignment_rating=_sorted_counts(
            Counter(record.alignment_rating.value for record in records)
        ),
        scope_stated_counts=_sorted_counts(
            Counter(record.scope_stated.value for record in records)
        ),
        non_claims_stated_counts=_sorted_counts(
            Counter(record.non_claims_stated.value for record in records)
        ),
        uncertainty_reported_counts=_sorted_counts(
            Counter(record.uncertainty_reported.value for record in records)
        ),
    )


def _render_count_section(title: str, counts: dict[str, int]) -> str:
    lines = [f"## {title}", "", "| Value | Count |", "| --- | ---: |"]
    if not counts:
        lines.append("| None | 0 |")
    else:
        lines.extend(f"| {key} | {value} |" for key, value in counts.items())
    return "\n".join(lines)


def render_summary_markdown(summary: AuditSummary) -> str:
    """Render audit summary statistics as Markdown."""

    sections = [
        "# Audit Summary",
        "",
        f"- Records: {summary.n_records}",
        f"- Unique papers: {summary.n_papers}",
        "",
        _render_count_section("Claim Types", summary.by_claim_type),
        "",
        _render_count_section("Alignment Ratings", summary.by_alignment_rating),
        "",
        _render_count_section("Scope Stated", summary.scope_stated_counts),
        "",
        _render_count_section("Non-claims Stated", summary.non_claims_stated_counts),
        "",
        _render_count_section("Uncertainty Reported", summary.uncertainty_reported_counts),
        "",
    ]
    return "\n".join(sections)
