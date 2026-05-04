# AGENTS.md

## Project

This repository supports a NeurIPS Position Paper titled:

"AI Papers Should State What Their Evaluations Do and Do Not Support"

The project builds a reproducible mini-audit and paper assets for a position paper about
Claim-Evidence Alignment Statements.

## Central Position

AI papers that make broad claims about reasoning, autonomy, safety, robustness, fairness,
deployment readiness, or general capability should state:

1. what the evaluation supports;
2. where that support applies;
3. what stronger interpretations remain unsupported.

## What This Repository Is

- A research operations repository.
- A structured audit system.
- A table and figure generation pipeline.
- A source of reproducible evidence for a position paper.

## What This Repository Is Not

- Not a benchmark.
- Not a model evaluation suite.
- Not an E&D artifact.
- Not a leaderboard.
- Not a method paper.
- Not an automated paper-writing system.

## Engineering Rules

1. Core logic belongs in `src/ceas/`.
2. Do not put core logic in notebooks.
3. Every feature must include tests.
4. Use type hints for public functions.
5. Prefer pure functions and small modules.
6. Do not download papers automatically unless explicitly requested.
7. Do not scrape copyrighted text.
8. Store only short quotes, paraphrases, metadata, and manually coded audit fields.
9. Do not invent citations.
10. Do not fabricate audit results.
11. Any generated table must trace to `data/audit/audit_main.csv` unless a test fixture is passed.
12. Any generated citation must trace to `data/citations/sources.bib`.
13. Do not use promotional language in generated summaries.
14. Treat the paper as a Position Paper, not an E&D submission.

## Quality Commands

Install:

```bash
make install
```

Run tests:

```bash
uv run --no-sync pytest
```

Run lint:

```bash
uv run --no-sync ruff check src tests scripts
```

Run formatting check:

```bash
uv run --no-sync ruff format --check src tests scripts
```

Run type checks:

```bash
uv run --no-sync mypy src/ceas
```

Run full quality gate:

```bash
make quality
```

Run seed-audit package build:

```bash
make seed-assets
```

## Expected Behavior For Every Task

For every implementation task:

- keep the diff focused;
- add or update tests;
- update docs if user-facing behavior changes;
- run relevant tests;
- report which commands were run;
- report any failing commands honestly.

## Out Of Scope Unless Explicitly Requested

- writing the final paper prose;
- collecting 30+ papers;
- adding web scraping;
- building a benchmark;
- training models;
- making unsupported claims about acceptance probability.
