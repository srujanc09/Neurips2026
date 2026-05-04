# Coding Guide

Each row codes one central claim from one paper or report. A paper can contribute multiple
rows, but the MVP should use one strongest claim per paper.

## Required Metadata

- `record_id`: unique row identifier.
- `paper_id`: stable identifier for the source.
- `title`, `authors`, `year`, `venue_or_source`, `url_or_doi`: citation-facing metadata.
- `paper_type`: one of the values in `configs/audit_schema.yml`.

## Claim Fields

- `claim_text`: concise claim text or paraphrase.
- `claim_location`: title, abstract, introduction, conclusion, press release/blog, or other.
- `claim_type`: coded topic such as reasoning, agent autonomy, safety, robustness, or
  LLM judge quality.
- `claim_strength`: narrow, moderate, broad, sweeping, or unclear.

## Evidence Fields

- `evidence_text`: concise description of the supporting evaluation evidence.
- `evidence_type`: benchmark score, human evaluation, LLM-as-judge, ablation, case study,
  simulation, real-world deployment, theoretical argument, literature synthesis, or other.
- `benchmark_or_eval_name`: optional named benchmark, suite, or study.

## Alignment Fields

- `scope_stated`: whether the paper states where the evidence supports the claim.
- `scope_text`: required when scope is `yes` or `partial`.
- `non_claims_stated`: whether stronger unsupported interpretations are stated.
- `non_claims_text`: required when non-claims are `yes` or `partial`.
- `limitations_linked_to_claim`: whether limitations are connected to the central claim.
- `alignment_rating`: strong, partial, weak, or unclear.
- `alignment_rationale`: concise explanation of the rating.

## Other Fields

- `uncertainty_reported`: whether uncertainty is reported.
- `uncertainty_text`: optional description of uncertainty reporting.
- `coder`: coder name or anonymized identifier.
- `coding_date`: ISO date.
- `include_in_main_paper`: whether the record is selected for the main paper.
- `notes`: optional coding notes.
