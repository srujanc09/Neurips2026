# Reviewer Guide

## Reproduce Outputs

```bash
make install
make quality
make assets
```

## Inspect Audit Records

Audit records live in `data/audit/audit_main.csv`. The checked-in file starts header-only
until human authors manually code records.

Validate manually coded records with:

```bash
uv run --no-sync ceas validate data/audit/audit_main.csv
```

Summarize records with:

```bash
uv run --no-sync ceas summarize data/audit/audit_main.csv
```

Check optional second-coder agreement with:

```bash
uv run --no-sync ceas agreement data/audit/audit_main.csv
```

Check the seed/main audit gates with:

```bash
uv run --no-sync ceas gate-report data/audit/audit_main.csv
```

Check the six-record seed audit specifically with:

```bash
uv run --no-sync ceas seed-report data/audit/audit_seed.csv
```

Build seed-only outputs under `outputs/seed/` with:

```bash
make seed-assets
```

Build the reviewer and author handoff package with:

```bash
make reviewer-package
```

Build the author adjudication report with:

```bash
make adjudication-report
```

The package is written to `outputs/reviewer_package/` and includes:

- a manifest;
- an author review checklist for provisional records;
- an adjudication report;
- a citation/source checklist;
- copied summary tables used for quick inspection.

## What The Audit Does Not Claim

The mini-audit does not estimate prevalence across AI papers. It is not a benchmark,
leaderboard, or systematic review. It is an illustrative evidence package for a reporting
norm.

## Interpreting Generated Tables

Generated tables trace to structured inputs. Audit summary tables trace to
`data/audit/audit_main.csv`; CEAS examples trace to `data/examples/ceas_examples.yml`;
before/after examples trace to `data/examples/before_after_claims.yml`.

Records with `coder=codex_assisted` are provisional. A human author should verify the
claim text, evidence mapping, scope, non-claims, and alignment rating before setting
`include_in_main_paper=true`.

Adjudication decisions live in `data/audit/audit_adjudication.csv`. Records should remain
`pending` until a human reviewer verifies the claim, evidence, scope, non-claims, and
citation fields. A record can be approved for main-paper use only when every verification
field is true and a reviewer plus review date are recorded.
