"""Render CEAS worked examples."""

from __future__ import annotations

from pathlib import Path

from ceas.schemas.ceas_record import CeasRecord
from ceas.utils.io import read_yaml, write_text


def load_ceas_examples(path: Path) -> list[CeasRecord]:
    """Load CEAS examples from YAML."""

    payload = read_yaml(path)
    raw_examples = payload.get("examples", payload) if isinstance(payload, dict) else payload
    if not isinstance(raw_examples, list):
        raise ValueError("CEAS examples YAML must contain a list or an 'examples' list.")
    return [CeasRecord.model_validate(item) for item in raw_examples]


def render_ceas_markdown(record: CeasRecord) -> str:
    """Render one CEAS example as Markdown."""

    return f"""# Claim-Evidence Alignment Statement: {record.example_id}

## Original claim

{record.original_claim}

## Aligned claim

{record.aligned_claim}

## Evidence

{record.evidence}

## Scope

{record.scope}

## Non-claims

{record.non_claims}
"""


def render_ceas_examples(path: Path, output_dir: Path) -> list[Path]:
    """Render all CEAS examples to Markdown files."""

    output_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for record in load_ceas_examples(path):
        output_path = output_dir / f"{record.example_id}.md"
        write_text(output_path, render_ceas_markdown(record))
        written.append(output_path)
    return written
