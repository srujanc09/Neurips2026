"""Typer CLI for audit validation and summaries."""

from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console

from ceas.analysis.agreement import compute_alignment_agreement
from ceas.analysis.scoring import render_gate_report_markdown, score_audit_gates
from ceas.analysis.summaries import render_summary_markdown, summarize_audit
from ceas.authoring.seed_audit import render_seed_report_markdown, score_seed_audit
from ceas.constants import (
    DEFAULT_ADJUDICATION_PATH,
    DEFAULT_AUDIT_PATH,
    DEFAULT_OUTPUT_DIR,
    DEFAULT_SEED_AUDIT_PATH,
)
from ceas.review.adjudication import (
    render_adjudication_report_markdown,
    write_adjudication_outputs,
)
from ceas.validation.audit_validator import assert_audit_valid

app = typer.Typer(help="Claim-Evidence Alignment Statement audit tools.")
console = Console()


@app.command()
def validate(
    audit_path: Annotated[Path, typer.Argument()] = DEFAULT_AUDIT_PATH,
) -> None:
    """Validate the structured audit file."""

    records = assert_audit_valid(audit_path)
    console.print(f"[green]Validated {len(records)} audit record(s).[/green]")


@app.command()
def summarize(
    audit_path: Annotated[Path, typer.Argument()] = DEFAULT_AUDIT_PATH,
) -> None:
    """Print a Markdown summary of the audit."""

    records = assert_audit_valid(audit_path)
    summary = summarize_audit(records)
    console.print(render_summary_markdown(summary))


@app.command()
def agreement(
    audit_path: Annotated[Path, typer.Argument()] = DEFAULT_AUDIT_PATH,
) -> None:
    """Print optional second-coder agreement for alignment ratings."""

    records = assert_audit_valid(audit_path)
    result = compute_alignment_agreement(records)
    console.print(result.to_dict())


@app.command("gate-report")
def gate_report(
    audit_path: Annotated[Path, typer.Argument()] = DEFAULT_AUDIT_PATH,
) -> None:
    """Print seed and main audit go/no-go gate status."""

    records = assert_audit_valid(audit_path)
    report = score_audit_gates(records)
    console.print(render_gate_report_markdown(report))


@app.command("seed-report")
def seed_report(
    audit_path: Annotated[Path, typer.Argument()] = DEFAULT_SEED_AUDIT_PATH,
) -> None:
    """Print seed-audit authoring readiness status."""

    records = assert_audit_valid(audit_path)
    report = score_seed_audit(records)
    console.print(render_seed_report_markdown(report))


@app.command("adjudication-report")
def adjudication_report(
    audit_path: Annotated[Path, typer.Option()] = DEFAULT_AUDIT_PATH,
    adjudication_path: Annotated[Path, typer.Option()] = DEFAULT_ADJUDICATION_PATH,
    output_dir: Annotated[Path, typer.Option()] = DEFAULT_OUTPUT_DIR,
    write_template: Annotated[bool, typer.Option()] = False,
) -> None:
    """Print and write author adjudication status."""

    report = write_adjudication_outputs(
        audit_path=audit_path,
        adjudication_path=adjudication_path,
        output_dir=output_dir,
        write_template=write_template,
    )
    console.print(render_adjudication_report_markdown(report))


if __name__ == "__main__":
    app()
