"""Build a compact reviewer and author handoff package."""

from __future__ import annotations

import shutil
from dataclasses import asdict
from pathlib import Path

from ceas.analysis.agreement import compute_alignment_agreement
from ceas.analysis.scoring import score_audit_gates
from ceas.analysis.summaries import summarize_audit
from ceas.constants import DEFAULT_ADJUDICATION_PATH, DEFAULT_AUDIT_PATH, DEFAULT_OUTPUT_DIR
from ceas.review.adjudication import (
    AdjudicationRecord,
    assert_no_unknown_adjudication_ids,
    build_adjudication_report,
    load_adjudication_records,
    render_adjudication_report_markdown,
)
from ceas.schemas.audit_record import AuditRecord
from ceas.utils.io import write_json, write_text
from ceas.validation.audit_validator import assert_audit_valid
from ceas.validation.citation_validator import validate_citations
from ceas.validation.consistency import check_audit_consistency


def build_reviewer_package(
    audit_path: Path = DEFAULT_AUDIT_PATH,
    output_dir: Path = DEFAULT_OUTPUT_DIR / "reviewer_package",
    source_output_dir: Path = DEFAULT_OUTPUT_DIR,
    adjudication_path: Path = DEFAULT_ADJUDICATION_PATH,
    bib_path: Path = Path("data/citations/sources.bib"),
    source_notes_path: Path = Path("data/citations/source_notes.yml"),
) -> dict[str, object]:
    """Build a reviewer package from validated audit and generated outputs."""

    records = assert_audit_valid(audit_path)
    summary = summarize_audit(records)
    gate_report = score_audit_gates(records)
    warnings = check_audit_consistency(records)
    agreement = compute_alignment_agreement(records)
    adjudication_records, adjudication_errors = load_adjudication_records(adjudication_path)
    if adjudication_errors:
        raise ValueError(
            "Adjudication validation failed with "
            f"{len(adjudication_errors)} row error(s): {adjudication_errors}"
        )
    adjudication_report = build_adjudication_report(records, adjudication_records)
    assert_no_unknown_adjudication_ids(adjudication_report)
    citation_report = validate_citations(bib_path, source_notes_path)
    if citation_report.errors:
        raise ValueError("; ".join(citation_report.errors))

    output_dir.mkdir(parents=True, exist_ok=True)
    copied_assets = _copy_review_assets(source_output_dir, output_dir)

    adjudication_by_id = {record.record_id: record for record in adjudication_records}
    author_checklist = _author_review_rows(records, adjudication_by_id)
    citation_checklist = _citation_review_rows(records)
    write_text(output_dir / "README.md", _render_reviewer_readme(summary.n_records))
    write_text(
        output_dir / "author_review_checklist.md", _render_author_checklist(author_checklist)
    )
    write_text(output_dir / "citation_source_checklist.md", _render_citation_checklist(records))
    write_json(output_dir / "author_review_checklist.json", author_checklist)
    write_json(output_dir / "citation_source_checklist.json", citation_checklist)
    write_json(output_dir / "consistency_warnings.json", [asdict(warning) for warning in warnings])
    write_json(output_dir / "agreement.json", agreement.to_dict())
    write_json(output_dir / "adjudication_report.json", adjudication_report.to_dict())
    write_text(
        output_dir / "adjudication_report.md",
        render_adjudication_report_markdown(adjudication_report),
    )
    write_json(output_dir / "gate_report.json", gate_report.to_dict())
    write_json(output_dir / "audit_summary.json", summary.to_dict())
    write_json(output_dir / "citation_validation.json", citation_report.to_dict())

    manifest: dict[str, object] = {
        "audit_path": str(audit_path),
        "n_records": summary.n_records,
        "n_papers": summary.n_papers,
        "seed_gate_passed": gate_report.seed_gate_passed,
        "main_gate_passed": gate_report.main_gate_passed,
        "n_consistency_warnings": len(warnings),
        "agreement_available": agreement.available,
        "adjudication_final_freeze_ready": adjudication_report.final_freeze_ready,
        "adjudication_pending_records": adjudication_report.pending_record_ids,
        "adjudication_invalid_approval_records": adjudication_report.invalid_approval_record_ids,
        "citation_errors": citation_report.errors,
        "provisional_records": [
            row["record_id"] for row in author_checklist if row["requires_author_review"]
        ],
        "copied_assets": [str(path) for path in copied_assets],
        "package_files": sorted(path.name for path in output_dir.iterdir() if path.is_file()),
    }
    write_json(output_dir / "manifest.json", manifest)
    return manifest


def _copy_review_assets(source_output_dir: Path, output_dir: Path) -> list[Path]:
    copied: list[Path] = []
    asset_specs = (
        ("audit_summary.md", "audit_summary.md"),
        ("gate_report.md", "gate_report.md"),
        ("tables/mini_audit_summary.md", "mini_audit_summary.md"),
        ("tables/ceas_template.md", "ceas_template.md"),
        ("tables/alternative_views.md", "alternative_views.md"),
        ("tables/before_after_claims.md", "before_after_claims.md"),
    )
    for source_name, target_name in asset_specs:
        source = source_output_dir / source_name
        if source.exists():
            target = output_dir / target_name
            shutil.copy2(source, target)
            copied.append(target)
    return copied


def _author_review_rows(
    records: list[AuditRecord],
    adjudication_by_id: dict[str, AdjudicationRecord],
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for record in records:
        notes = record.notes or ""
        adjudication = adjudication_by_id.get(record.record_id)
        approved_by_adjudication = (
            adjudication.approved_for_main_paper if adjudication is not None else False
        )
        requires_author_review = not approved_by_adjudication and (
            record.coder == "codex_assisted"
            or "human author verification required" in notes.lower()
            or not record.include_in_main_paper
        )
        rows.append(
            {
                "record_id": record.record_id,
                "paper_id": record.paper_id,
                "title": record.title,
                "claim_type": record.claim_type.value,
                "alignment_rating": record.alignment_rating.value,
                "include_in_main_paper": record.include_in_main_paper,
                "coder": record.coder,
                "verification_status": (
                    adjudication.verification_status.value if adjudication else "pending"
                ),
                "claim_verified": adjudication.claim_verified if adjudication else False,
                "evidence_verified": adjudication.evidence_verified if adjudication else False,
                "scope_verified": adjudication.scope_verified if adjudication else False,
                "non_claims_verified": (
                    adjudication.non_claims_verified if adjudication else False
                ),
                "citation_verified": adjudication.citation_verified if adjudication else False,
                "approved_for_main_paper": (
                    adjudication.approved_for_main_paper if adjudication else False
                ),
                "verified_fields": _verified_fields_summary(adjudication),
                "requires_author_review": requires_author_review,
                "review_action": _review_action(record, adjudication, requires_author_review),
            }
        )
    return rows


def _citation_review_rows(records: list[AuditRecord]) -> list[dict[str, str]]:
    return [
        {
            "paper_id": record.paper_id,
            "title": record.title,
            "url_or_doi": str(record.url_or_doi),
            "review_action": "Confirm BibTeX key, title, authors, year, and URL before submission.",
        }
        for record in records
    ]


def _review_action(
    record: AuditRecord,
    adjudication: AdjudicationRecord | None,
    requires_author_review: bool,
) -> str:
    if adjudication and adjudication.approved_for_main_paper:
        return "Approved for main-paper use; re-check only if the coded audit row changes."
    if adjudication and adjudication.verification_status.value == "exclude":
        return "Excluded by adjudication; keep out of paper evidence unless reviewed again."
    if not requires_author_review:
        return "No provisional flag detected; still spot-check before submission."
    return (
        "Verify title/abstract claim, evidence mapping, scope, non-claims, and "
        f"citation for {record.record_id} in data/audit/audit_adjudication.csv."
    )


def _verified_fields_summary(adjudication: AdjudicationRecord | None) -> str:
    if adjudication is None:
        return "0/5"
    verified_count = sum(
        [
            adjudication.claim_verified,
            adjudication.evidence_verified,
            adjudication.scope_verified,
            adjudication.non_claims_verified,
            adjudication.citation_verified,
        ]
    )
    return f"{verified_count}/5"


def _render_reviewer_readme(n_records: int) -> str:
    return "\n".join(
        [
            "# Reviewer Package",
            "",
            f"This package summarizes {n_records} structured audit record(s).",
            "",
            (
                "The current audit may contain Codex-assisted provisional coding. Treat "
                "this package as an author review handoff, not final paper evidence, "
                "until every provisional record is checked by a human author."
            ),
            "",
            "Recommended review order:",
            "",
            "1. Read `author_review_checklist.md`.",
            "2. Check `citation_source_checklist.md` against `data/citations/sources.bib`.",
            "3. Inspect `audit_summary.md` and `mini_audit_summary.md`.",
            "4. Review `adjudication_report.md`.",
            "5. Review `consistency_warnings.json` and `agreement.json`.",
            "6. Regenerate with `make reviewer-package` after any audit edits.",
            "",
        ]
    )


def _render_author_checklist(rows: list[dict[str, object]]) -> str:
    lines = [
        "# Author Review Checklist",
        "",
        (
            "| Record | Paper | Claim type | Rating | Status | Verified | "
            "Approved | Review required | Action |"
        ),
        "| --- | --- | --- | --- | --- | ---: | --- | --- | --- |",
    ]
    for row in rows:
        lines.append(
            "| {record_id} | {paper_id} | {claim_type} | {alignment_rating} | "
            "{verification_status} | {verified_fields} | {approved_for_main_paper} | "
            "{requires_author_review} | {review_action} |".format(**row)
        )
    lines.append("")
    return "\n".join(lines)


def _render_citation_checklist(records: list[AuditRecord]) -> str:
    lines = [
        "# Citation Source Checklist",
        "",
        "| Paper ID | Title | URL/DOI | Review action |",
        "| --- | --- | --- | --- |",
    ]
    for row in _citation_review_rows(records):
        lines.append("| {paper_id} | {title} | {url_or_doi} | {review_action} |".format(**row))
    lines.append("")
    return "\n".join(lines)
