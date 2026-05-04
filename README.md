# claim-evidence-alignment

Research operations infrastructure for a NeurIPS Position Paper arguing that AI papers
making broad claims should state what their evaluations do and do not support.

The repository supports a small, reproducible mini-audit and generated paper assets:

- structured audit validation;
- summary statistics;
- Claim-Evidence Alignment Statement (CEAS) examples;
- deterministic Markdown and LaTeX tables;
- simple generated figures;
- reviewer-facing reproducibility docs.

This is not a benchmark project, leaderboard, model evaluation suite, or automated
paper-writing system. The paper's contribution is the reporting norm; the code exists to
make the supporting evidence package inspectable and reproducible.

## Quick Start

```bash
make install
make quality
```

Validate the audit:

```bash
uv run --no-sync ceas validate data/audit/audit_main.csv
```

Summarize the audit:

```bash
uv run --no-sync ceas summarize data/audit/audit_main.csv
```

Build generated paper assets:

```bash
make assets
make reviewer-package
make adjudication-report
make paper-pdf
```

Prepare and check the six-record seed audit:

```bash
make seed-report
make seed-assets
```

Use `data/audit/audit_seed_template.csv` as the blank authoring helper.

The checked-in `data/audit/audit_main.csv` is intentionally header-only. Human authors
should manually code paper records before using generated outputs as evidence.

## Repository Map

- `src/ceas/`: package logic for schemas, validation, analysis, and rendering.
- `data/audit/`: manually coded audit CSV files.
- `data/examples/`: CEAS and before/after example inputs.
- `outputs/`: generated assets.
- `docs/`: reviewer and author workflow documentation.
- `paper/`: LaTeX draft and generated-asset inclusion points.

## Guardrails

- Do not fabricate audit records or citations.
- Do not add scraping or automated paper collection.
- Do not treat audit summaries as population prevalence estimates.
- Do not turn the project into an E&D artifact or benchmark.
- Ensure final paper prose is substantially human-written before submission.
