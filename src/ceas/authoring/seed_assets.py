"""Build a seed-audit-specific reviewer package."""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

from ceas.analysis.agreement import compute_alignment_agreement
from ceas.analysis.scoring import render_gate_report_markdown, score_audit_gates
from ceas.analysis.summaries import render_summary_markdown, summarize_audit
from ceas.authoring.seed_audit import render_seed_report_markdown, score_seed_audit
from ceas.constants import (
    DEFAULT_BEFORE_AFTER_PATH,
    DEFAULT_CEAS_EXAMPLES_PATH,
    DEFAULT_SEED_AUDIT_PATH,
)
from ceas.rendering.ceas_template import render_ceas_examples
from ceas.rendering.figures import write_all_figures
from ceas.rendering.tables import write_all_tables
from ceas.utils.io import write_json, write_text
from ceas.validation.audit_validator import assert_audit_valid
from ceas.validation.citation_validator import validate_citations
from ceas.validation.consistency import check_audit_consistency
from ceas.validation.text_checks import assert_neutral_generated_text


def build_seed_assets(
    audit_path: Path = DEFAULT_SEED_AUDIT_PATH,
    output_dir: Path = Path("outputs/seed"),
    ceas_examples_path: Path = DEFAULT_CEAS_EXAMPLES_PATH,
    before_after_path: Path = DEFAULT_BEFORE_AFTER_PATH,
    bib_path: Path = Path("data/citations/sources.bib"),
    source_notes_path: Path = Path("data/citations/source_notes.yml"),
) -> dict[str, object]:
    """Build the seed-audit package and return the build report."""

    records = assert_audit_valid(audit_path)
    warnings = check_audit_consistency(records)
    summary = summarize_audit(records)
    agreement = compute_alignment_agreement(records)
    gate_report = score_audit_gates(records)
    seed_report = score_seed_audit(records)
    citation_report = validate_citations(bib_path, source_notes_path)
    if citation_report.errors:
        raise ValueError("; ".join(citation_report.errors))

    output_dir.mkdir(parents=True, exist_ok=True)
    summary_markdown = render_summary_markdown(summary)
    seed_report_markdown = render_seed_report_markdown(seed_report)
    assert_neutral_generated_text(summary_markdown)
    assert_neutral_generated_text(seed_report_markdown)

    write_json(output_dir / "audit_summary.json", summary.to_dict())
    write_text(output_dir / "audit_summary.md", summary_markdown)
    write_json(output_dir / "consistency_warnings.json", [asdict(warning) for warning in warnings])
    write_json(output_dir / "agreement.json", agreement.to_dict())
    write_json(output_dir / "gate_report.json", gate_report.to_dict())
    write_text(output_dir / "gate_report.md", render_gate_report_markdown(gate_report))
    write_json(output_dir / "seed_audit_report.json", seed_report.to_dict())
    write_text(output_dir / "seed_audit_report.md", seed_report_markdown)
    write_json(output_dir / "citation_validation.json", citation_report.to_dict())

    table_paths = write_all_tables(records, before_after_path, output_dir / "tables")
    figure_paths = write_all_figures(records, output_dir / "figures")
    ceas_paths = render_ceas_examples(ceas_examples_path, output_dir / "ceas_examples")

    report: dict[str, object] = {
        "audit_path": str(audit_path),
        "output_dir": str(output_dir),
        "n_records": summary.n_records,
        "n_warnings": len(warnings),
        "seed_ready_for_go_no_go_review": seed_report.ready_for_go_no_go_review,
        "seed_missing_requirements": seed_report.missing_requirements,
        "seed_gate_passed": gate_report.seed_gate_passed,
        "main_gate_passed": gate_report.main_gate_passed,
        "agreement_available": agreement.available,
        "citation_errors": citation_report.errors,
        "tables": [str(path) for path in table_paths],
        "figures": [str(path) for path in figure_paths],
        "ceas_examples": [str(path) for path in ceas_paths],
    }
    write_json(output_dir / "build_report.json", report)
    return report
