from pathlib import Path

from ceas.review.package import build_reviewer_package


def test_build_reviewer_package_from_main_audit(tmp_path: Path) -> None:
    manifest = build_reviewer_package(
        audit_path=Path("data/audit/audit_main.csv"),
        output_dir=tmp_path,
        source_output_dir=Path("outputs"),
    )

    assert manifest["n_records"] == 12
    assert manifest["main_gate_passed"] is True
    assert manifest["adjudication_final_freeze_ready"] is True
    assert len(manifest["adjudication_pending_records"]) == 0
    assert len(manifest["provisional_records"]) == 0
    assert (tmp_path / "manifest.json").exists()
    assert (tmp_path / "author_review_checklist.md").exists()
    assert (tmp_path / "citation_source_checklist.md").exists()
    assert (tmp_path / "adjudication_report.md").exists()


def test_reviewer_package_copies_available_assets(tmp_path: Path) -> None:
    build_reviewer_package(
        audit_path=Path("data/audit/audit_main.csv"),
        output_dir=tmp_path,
        source_output_dir=Path("outputs"),
    )

    assert (tmp_path / "audit_summary.md").exists()
    assert (tmp_path / "mini_audit_summary.md").exists()
