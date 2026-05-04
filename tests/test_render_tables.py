from pathlib import Path

from ceas.rendering.tables import (
    render_ceas_template_table_latex,
    render_ceas_template_table_markdown,
    render_mini_audit_summary_markdown,
    write_all_tables,
)
from ceas.validation.audit_validator import assert_audit_valid


def test_ceas_template_tables_render() -> None:
    markdown = render_ceas_template_table_markdown()
    latex = render_ceas_template_table_latex()

    assert "| Claim |" in markdown
    assert "\\begin{tabular}" in latex


def test_mini_audit_summary_uses_records() -> None:
    records = assert_audit_valid(Path("tests/fixtures/tiny_audit_valid.csv"))
    rendered = render_mini_audit_summary_markdown(records)

    assert "agent_autonomy" in rendered
    assert "llm_judge_quality" in rendered


def test_write_all_tables(tmp_path: Path) -> None:
    records = assert_audit_valid(Path("tests/fixtures/tiny_audit_valid.csv"))
    written = write_all_tables(records, Path("data/examples/before_after_claims.yml"), tmp_path)

    assert len(written) == 10
    assert (tmp_path / "mini_audit_summary.md").exists()
    assert (tmp_path / "alternative_views.tex").exists()
