# Audit Protocol

## Goal

The audit illustrates whether central AI paper claims are explicitly aligned with the
evaluation evidence used to support them. It is designed to support a Position Paper, not
to estimate population-level prevalence.

## Inclusion Criteria

Include papers or reports that are recent, public, citeable, and make a central empirical
claim about AI capability, reasoning, autonomy, safety, robustness, fairness, deployment
readiness, or evaluation quality.

## Exclusion Criteria

Exclude purely theoretical papers, papers without empirical claims, papers where the
relevant sections cannot be inspected, and blog posts unless they are explicitly coded as
secondary examples.

## Claim Selection Rule

For each paper, code the strongest central claim from this order:

1. title;
2. abstract;
3. first two pages of introduction;
4. conclusion.

Do not cherry-pick minor claims buried in the paper.

## Evidence Selection Rule

Select the evidence the paper itself appears to use for the central claim, such as a main
benchmark table, human evaluation, LLM-as-judge comparison, deployment case study, or main
ablation.

## Coding Procedure

Record the claim, evidence, scope, non-claims, uncertainty reporting, and an alignment
rationale. Use short excerpts only when necessary. Prefer paraphrase and metadata over
long quoted text.

## Alignment Ratings

- `strong`: specific claim, direct evidence, stated scope, and non-claims or limitations
  tied to the claim.
- `partial`: evidence supports a narrower claim and some scope is stated.
- `weak`: broad claim, narrow proxy evidence, and missing or weak scope/non-claims.
- `unclear`: the claim or evidence mapping cannot be rated confidently.

## Limitations

The audit is illustrative. It should not be described as a benchmark, leaderboard,
systematic review, or prevalence estimate unless the sampling protocol is expanded and
pre-specified.

## Optional Reliability Check

If a second coder is available, fill the optional `coder_2`, `alignment_rating_coder_2`,
`scope_stated_coder_2`, and `non_claims_stated_coder_2` fields. The command
`uv run --no-sync ceas agreement data/audit/audit_main.csv` reports percent agreement and
Cohen's kappa when enough second-coded records exist.

## Author Adjudication

Codex-assisted records are provisional until reviewed by a human author. Use
`data/audit/audit_adjudication.csv` to record `pending`, `approved`, `revise`, or
`exclude` status. A record should not be approved for main-paper evidence unless claim,
evidence, scope, non-claims, and citation fields have all been verified.

Generate the report with:

```bash
make adjudication-report
```

## Go/No-Go Gates

Use `uv run --no-sync ceas gate-report data/audit/audit_main.csv` after coding records.
The seed gate checks the six-paper MVP criteria. The main gate checks the twelve-paper
readiness criteria. Passing a gate does not imply the argument is correct; it only means
the pre-specified audit coverage checks are satisfied.

For the first six records, use `docs/seed_audit_authoring.md` and
`data/audit/audit_seed_template.csv`. Then run
`uv run --no-sync ceas seed-report data/audit/audit_seed.csv`.
