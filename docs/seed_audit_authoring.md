# Seed Audit Authoring Pack

The seed audit is the first human-coded test of the position paper's evidence package.
It should contain exactly six manually coded records:

| Bucket | Required records | Suggested `claim_type` values |
| --- | ---: | --- |
| reasoning_or_capability | 2 | `reasoning`, `planning`, `general_capability` |
| agent_or_tool_use | 2 | `agent_autonomy`, `tool_use` |
| llm_as_judge_or_evaluation | 2 | `llm_judge_quality` |

## Files

- `data/audit/audit_seed.csv`: the real manually coded seed audit.
- `data/audit/audit_seed_template.csv`: a six-row blank authoring helper.
- `outputs/seed_audit_report.md`: generated seed readiness report.
- `outputs/seed/`: seed-specific summary, warning, table, figure, and CEAS outputs.

## How To Fill The Seed Audit

1. Copy the header from `audit_seed.csv` or use `audit_seed_template.csv` as a starting
   point.
2. Replace template `record_id` values with stable IDs if preferred.
3. Fill every required audit field from inspected paper/report content.
4. Use short excerpts only when necessary; prefer concise paraphrase and metadata.
5. Do not add citations unless the source is verified in `data/citations/sources.bib`.
6. Leave optional second-coder fields blank unless a second coder independently coded the
   record.

## Validation And Reporting

Validate the seed audit:

```bash
uv run --no-sync ceas validate data/audit/audit_seed.csv
```

Generate a seed readiness report:

```bash
uv run --no-sync ceas seed-report data/audit/audit_seed.csv
```

Or use Make:

```bash
make seed-report
```

Build the full seed-audit output package:

```bash
make seed-assets
```

This writes a seed-specific package under `outputs/seed/` without syncing those outputs
into the paper skeleton. Use this while the six-record seed audit is still being
developed.

The seed report is ready only when:

- at least 6 records are coded;
- each required bucket has 2 records;
- at least 4 records are partial, weak, or unclear;
- at least 4 records lack full non-claims;
- at least 3 records show a claim/evidence scope gap.

Passing the seed report does not prove the paper's position. It only means the
pre-specified MVP evidence checks are satisfied and the authors can make a go/no-go
judgment.
