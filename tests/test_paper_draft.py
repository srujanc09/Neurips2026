import re
from pathlib import Path

from ceas.validation.audit_validator import assert_audit_valid

PAPER_DIR = Path("paper")
SECTION_DIR = PAPER_DIR / "sections"


def _section_text(name: str) -> str:
    return (SECTION_DIR / name).read_text(encoding="utf-8")


def test_paper_sections_are_not_placeholder_only() -> None:
    section_paths = sorted(SECTION_DIR.glob("*.tex"))

    assert section_paths
    for path in section_paths:
        text = path.read_text(encoding="utf-8")
        assert "Placeholder" not in text
        assert len(text.split()) > 20


def test_required_generated_assets_are_referenced() -> None:
    paper_text = "\n".join(path.read_text(encoding="utf-8") for path in SECTION_DIR.glob("*.tex"))

    required_paths = [
        "generated/tables/ceas_template.tex",
        "generated/tables/mini_audit_summary.tex",
        "generated/tables/before_after_claims.tex",
        "generated/tables/alternative_views.tex",
        "generated/figures/alignment_counts.pdf",
        "generated/figures/scope_nonclaims_reporting.pdf",
    ]
    for required_path in required_paths:
        assert required_path in paper_text


def test_paper_references_include_approved_audit_keys() -> None:
    records = assert_audit_valid(Path("data/audit/audit_main.csv"))
    approved_keys = {record.paper_id for record in records if record.include_in_main_paper}
    reference_text = (PAPER_DIR / "references.bib").read_text(encoding="utf-8")
    reference_keys = set(re.findall(r"@\w+\{([^,]+),", reference_text))

    assert len(approved_keys) == 12
    assert approved_keys <= reference_keys
    assert len(reference_keys) == 12


def test_title_abstract_and_introduction_state_position() -> None:
    main_text = (PAPER_DIR / "main.tex").read_text(encoding="utf-8")
    abstract_text = _section_text("00_abstract.tex")
    introduction_text = _section_text("01_introduction.tex")

    assert "AI Papers Should State What Their Evaluations Do and Do Not Support" in main_text
    assert "This position paper argues" in abstract_text
    assert "\\textbf{This paper argues" in introduction_text
    assert "Claim--Evidence Alignment Statement" in abstract_text
    assert "Claim--Evidence Alignment Statement" in introduction_text


def test_submission_docs_exist_and_are_outside_paper() -> None:
    rationale_path = Path("docs/submission_rationale.md")
    disclosure_path = Path("docs/ai_use_disclosure.md")
    main_text = (PAPER_DIR / "main.tex").read_text(encoding="utf-8")
    rationale_text = rationale_path.read_text(encoding="utf-8")
    disclosure_text = disclosure_path.read_text(encoding="utf-8")

    assert rationale_path.exists()
    assert disclosure_path.exists()
    assert len(rationale_text.split()) <= 250
    assert "Position Paper Track" in rationale_text
    assert "substantially written and revised by human authors" in disclosure_text
    assert "submission_rationale" not in main_text
    assert "ai_use_disclosure" not in main_text
