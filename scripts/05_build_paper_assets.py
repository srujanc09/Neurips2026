"""Build all reproducible paper assets."""

from __future__ import annotations

import argparse
import shutil
from dataclasses import asdict
from pathlib import Path

from ceas.analysis.agreement import compute_alignment_agreement
from ceas.analysis.scoring import render_gate_report_markdown, score_audit_gates
from ceas.analysis.summaries import render_summary_markdown, summarize_audit
from ceas.constants import (
    DEFAULT_AUDIT_PATH,
    DEFAULT_BEFORE_AFTER_PATH,
    DEFAULT_CEAS_EXAMPLES_PATH,
    DEFAULT_OUTPUT_DIR,
)
from ceas.rendering.ceas_template import render_ceas_examples
from ceas.rendering.figures import write_all_figures
from ceas.rendering.tables import write_all_tables
from ceas.utils.io import write_json, write_text
from ceas.validation.audit_validator import assert_audit_valid
from ceas.validation.citation_validator import validate_citations
from ceas.validation.consistency import check_audit_consistency
from ceas.validation.text_checks import assert_neutral_generated_text


def main() -> None:
    parser = argparse.ArgumentParser(description="Build all reproducible paper assets.")
    parser.add_argument("--audit-path", type=Path, default=DEFAULT_AUDIT_PATH)
    parser.add_argument("--ceas-examples", type=Path, default=DEFAULT_CEAS_EXAMPLES_PATH)
    parser.add_argument("--before-after", type=Path, default=DEFAULT_BEFORE_AFTER_PATH)
    parser.add_argument("--bib", type=Path, default=Path("data/citations/sources.bib"))
    parser.add_argument(
        "--source-notes",
        type=Path,
        default=Path("data/citations/source_notes.yml"),
    )
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument(
        "--skip-paper-sync",
        action="store_true",
        help="Do not copy generated assets into paper/generated.",
    )
    args = parser.parse_args()

    records = assert_audit_valid(args.audit_path)
    warnings = check_audit_consistency(records)
    summary = summarize_audit(records)
    agreement = compute_alignment_agreement(records)
    gate_report = score_audit_gates(records)
    citation_report = validate_citations(args.bib, args.source_notes)
    if citation_report.errors:
        raise SystemExit("; ".join(citation_report.errors))

    summary_markdown = render_summary_markdown(summary)
    assert_neutral_generated_text(summary_markdown)
    write_json(args.output_dir / "audit_summary.json", summary.to_dict())
    write_text(args.output_dir / "audit_summary.md", summary_markdown)
    warning_payload = [asdict(warning) for warning in warnings]
    write_json(args.output_dir / "consistency_warnings.json", warning_payload)
    write_json(args.output_dir / "agreement.json", agreement.to_dict())
    write_json(args.output_dir / "gate_report.json", gate_report.to_dict())
    write_text(args.output_dir / "gate_report.md", render_gate_report_markdown(gate_report))
    write_json(args.output_dir / "citation_validation.json", citation_report.to_dict())

    table_paths = write_all_tables(records, args.before_after, args.output_dir / "tables")
    figure_paths = write_all_figures(records, args.output_dir / "figures")
    ceas_paths = render_ceas_examples(args.ceas_examples, args.output_dir / "ceas_examples")
    synced_paths: list[Path] = []
    if not args.skip_paper_sync:
        synced_paths = _sync_to_paper_generated(args.output_dir, Path("paper/generated"))

    report = {
        "audit_path": str(args.audit_path),
        "n_records": summary.n_records,
        "n_warnings": len(warnings),
        "agreement_available": agreement.available,
        "seed_gate_passed": gate_report.seed_gate_passed,
        "main_gate_passed": gate_report.main_gate_passed,
        "citation_errors": citation_report.errors,
        "tables": [str(path) for path in table_paths],
        "figures": [str(path) for path in figure_paths],
        "ceas_examples": [str(path) for path in ceas_paths],
        "paper_generated": [str(path) for path in synced_paths],
    }
    write_json(args.output_dir / "build_report.json", report)
    print(
        "Built assets: "
        f"{len(table_paths)} table file(s), "
        f"{len(figure_paths)} figure file(s), "
        f"{len(ceas_paths)} CEAS example file(s), "
        f"{len(synced_paths)} paper sync file(s), "
        f"{len(warnings)} warning(s)."
    )


def _sync_to_paper_generated(output_dir: Path, paper_generated_dir: Path) -> list[Path]:
    synced: list[Path] = []
    for subdir in ("tables", "figures", "ceas_examples"):
        source_dir = output_dir / subdir
        target_dir = paper_generated_dir / subdir
        if target_dir.exists():
            shutil.rmtree(target_dir)
        target_dir.mkdir(parents=True, exist_ok=True)
        if not source_dir.exists():
            continue
        for source in sorted(source_dir.iterdir()):
            if source.is_file():
                target = target_dir / source.name
                shutil.copy2(source, target)
                synced.append(target)
    return synced


if __name__ == "__main__":
    main()
