"""Generate simple deterministic figures from validated audit records."""

from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from ceas.schemas.audit_record import AuditRecord


def _save_figure(fig: Figure, output_base: Path) -> list[Path]:
    output_base.parent.mkdir(parents=True, exist_ok=True)
    paths = [output_base.with_suffix(".png"), output_base.with_suffix(".pdf")]
    for path in paths:
        fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return paths


def plot_alignment_counts(records: list[AuditRecord], output_base: Path) -> list[Path]:
    """Plot counts by alignment rating."""

    counts = Counter(record.alignment_rating.value for record in records)
    labels = sorted(counts) or ["none"]
    values = [counts[label] for label in labels] if counts else [0]
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(labels, values)
    ax.set_title("Alignment rating counts")
    ax.set_xlabel("Alignment rating")
    ax.set_ylabel("Records")
    ax.set_ylim(bottom=0)
    return _save_figure(fig, output_base)


def plot_scope_nonclaims_reporting(records: list[AuditRecord], output_base: Path) -> list[Path]:
    """Plot scope and non-claims reporting counts."""

    scope_counts = Counter(record.scope_stated.value for record in records)
    non_claim_counts = Counter(record.non_claims_stated.value for record in records)
    labels = sorted(set(scope_counts) | set(non_claim_counts)) or ["none"]
    x_positions = list(range(len(labels)))
    width = 0.35

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(
        [position - width / 2 for position in x_positions],
        [scope_counts[label] for label in labels],
        width=width,
        label="Scope",
    )
    ax.bar(
        [position + width / 2 for position in x_positions],
        [non_claim_counts[label] for label in labels],
        width=width,
        label="Non-claims",
    )
    ax.set_title("Scope and non-claims reporting")
    ax.set_xlabel("Coding value")
    ax.set_ylabel("Records")
    ax.set_xticks(x_positions, labels)
    ax.legend()
    ax.set_ylim(bottom=0)
    return _save_figure(fig, output_base)


def plot_alignment_by_claim_type(records: list[AuditRecord], output_base: Path) -> list[Path]:
    """Plot stacked alignment counts by claim type."""

    grouped: dict[str, Counter[str]] = defaultdict(Counter)
    for record in records:
        grouped[record.claim_type.value][record.alignment_rating.value] += 1

    claim_types = sorted(grouped) or ["none"]
    ratings = sorted({rating for counts in grouped.values() for rating in counts}) or ["none"]
    fig, ax = plt.subplots(figsize=(8, 4))
    bottoms = [0] * len(claim_types)
    for rating in ratings:
        values = [grouped[claim_type][rating] for claim_type in claim_types]
        ax.bar(claim_types, values, bottom=bottoms, label=rating)
        bottoms = [bottom + value for bottom, value in zip(bottoms, values, strict=True)]
    ax.set_title("Alignment rating by claim type")
    ax.set_xlabel("Claim type")
    ax.set_ylabel("Records")
    ax.tick_params(axis="x", rotation=30)
    ax.legend()
    ax.set_ylim(bottom=0)
    return _save_figure(fig, output_base)


def plot_ceas_flow(output_base: Path) -> list[Path]:
    """Render a simple CEAS inference-chain schematic."""

    fig, ax = plt.subplots(figsize=(8, 2.4))
    ax.axis("off")
    labels = ["Evaluation result", "Evidence statement", "Scoped claim", "Non-claims"]
    x_positions = [0.08, 0.34, 0.60, 0.84]
    for index, (label, x_position) in enumerate(zip(labels, x_positions, strict=True)):
        ax.text(
            x_position,
            0.55,
            label,
            ha="center",
            va="center",
            bbox={"boxstyle": "round,pad=0.35", "facecolor": "white", "edgecolor": "black"},
            transform=ax.transAxes,
        )
        if index < len(labels) - 1:
            ax.annotate(
                "",
                xy=(x_positions[index + 1] - 0.11, 0.55),
                xytext=(x_position + 0.11, 0.55),
                arrowprops={"arrowstyle": "->"},
                xycoords=ax.transAxes,
            )
    ax.set_title("Claim-Evidence Alignment Statement flow")
    return _save_figure(fig, output_base)


def write_all_figures(records: list[AuditRecord], output_dir: Path) -> list[Path]:
    """Write all deterministic figures."""

    output_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    written.extend(plot_ceas_flow(output_dir / "ceas_flow"))
    written.extend(plot_alignment_counts(records, output_dir / "alignment_counts"))
    written.extend(plot_alignment_by_claim_type(records, output_dir / "alignment_by_claim_type"))
    written.extend(
        plot_scope_nonclaims_reporting(records, output_dir / "scope_nonclaims_reporting")
    )
    return written
