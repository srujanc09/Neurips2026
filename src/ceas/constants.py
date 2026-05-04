"""Shared constants for repository defaults."""

from pathlib import Path

DEFAULT_AUDIT_PATH = Path("data/audit/audit_main.csv")
DEFAULT_SEED_AUDIT_PATH = Path("data/audit/audit_seed.csv")
DEFAULT_SEED_TEMPLATE_PATH = Path("data/audit/audit_seed_template.csv")
DEFAULT_ADJUDICATION_PATH = Path("data/audit/audit_adjudication.csv")
DEFAULT_CEAS_EXAMPLES_PATH = Path("data/examples/ceas_examples.yml")
DEFAULT_BEFORE_AFTER_PATH = Path("data/examples/before_after_claims.yml")
DEFAULT_OUTPUT_DIR = Path("outputs")

AUDIT_COLUMNS: tuple[str, ...] = (
    "record_id",
    "paper_id",
    "title",
    "authors",
    "year",
    "venue_or_source",
    "paper_type",
    "url_or_doi",
    "claim_text",
    "claim_location",
    "claim_type",
    "claim_strength",
    "evidence_text",
    "evidence_type",
    "benchmark_or_eval_name",
    "scope_stated",
    "scope_text",
    "non_claims_stated",
    "non_claims_text",
    "uncertainty_reported",
    "uncertainty_text",
    "limitations_linked_to_claim",
    "alignment_rating",
    "alignment_rationale",
    "coder",
    "coding_date",
    "include_in_main_paper",
    "notes",
    "coder_2",
    "alignment_rating_coder_2",
    "scope_stated_coder_2",
    "non_claims_stated_coder_2",
    "adjudicated_alignment_rating",
    "adjudication_notes",
)
