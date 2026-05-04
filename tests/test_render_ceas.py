from pathlib import Path

from ceas.rendering.ceas_template import (
    load_ceas_examples,
    render_ceas_examples,
    render_ceas_markdown,
)
from ceas.schemas.ceas_record import CeasRecord


def test_render_ceas_markdown_contains_required_sections() -> None:
    record = CeasRecord(
        example_id="reasoning_example",
        domain="reasoning",
        original_claim="Model X reasons better.",
        aligned_claim="Model X scores higher on benchmark Y.",
        evidence="Accuracy on benchmark Y.",
        scope="Benchmark Y under the reported prompt.",
        non_claims="Does not establish general reasoning.",
    )

    rendered = render_ceas_markdown(record)

    assert "Original claim" in rendered
    assert "Aligned claim" in rendered
    assert "Evidence" in rendered
    assert "Scope" in rendered
    assert "Non-claims" in rendered


def test_load_and_render_ceas_examples(tmp_path: Path) -> None:
    examples = load_ceas_examples(Path("tests/fixtures/ceas_examples.yml"))
    written = render_ceas_examples(Path("tests/fixtures/ceas_examples.yml"), tmp_path)

    assert len(examples) == 1
    assert len(written) == 1
    assert written[0].read_text(encoding="utf-8").startswith("# Claim-Evidence Alignment Statement")
