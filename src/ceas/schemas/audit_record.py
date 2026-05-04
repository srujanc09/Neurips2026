"""Structured record for one coded claim-evidence audit unit."""

from datetime import date

from pydantic import BaseModel, Field, HttpUrl, ValidationInfo, field_validator

from ceas.schemas.enums import (
    AlignmentRating,
    ClaimLocation,
    ClaimStrength,
    ClaimType,
    EvidenceType,
    PaperType,
    TernaryCode,
    UncertaintyCode,
)


class AuditRecord(BaseModel):
    """One manually coded claim from an AI paper or report."""

    record_id: str = Field(min_length=1)
    paper_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    authors: str = Field(min_length=1)
    year: int = Field(ge=2010, le=2100)
    venue_or_source: str = Field(min_length=1)
    paper_type: PaperType
    url_or_doi: str | HttpUrl

    claim_text: str = Field(min_length=1)
    claim_location: ClaimLocation
    claim_type: ClaimType
    claim_strength: ClaimStrength

    evidence_text: str = Field(min_length=1)
    evidence_type: EvidenceType
    benchmark_or_eval_name: str | None = None

    scope_stated: TernaryCode
    scope_text: str | None = None

    non_claims_stated: TernaryCode
    non_claims_text: str | None = None

    uncertainty_reported: UncertaintyCode
    uncertainty_text: str | None = None

    limitations_linked_to_claim: TernaryCode
    alignment_rating: AlignmentRating
    alignment_rationale: str = Field(min_length=1)

    coder: str = Field(min_length=1)
    coding_date: date
    include_in_main_paper: bool = False
    notes: str | None = None

    coder_2: str | None = None
    alignment_rating_coder_2: AlignmentRating | None = None
    scope_stated_coder_2: TernaryCode | None = None
    non_claims_stated_coder_2: TernaryCode | None = None
    adjudicated_alignment_rating: AlignmentRating | None = None
    adjudication_notes: str | None = None

    @field_validator("scope_text")
    @classmethod
    def scope_text_required_when_scope_present(
        cls, value: str | None, info: ValidationInfo
    ) -> str | None:
        scope_stated = info.data.get("scope_stated")
        if scope_stated in {TernaryCode.YES, TernaryCode.PARTIAL} and not value:
            raise ValueError("scope_text is required when scope_stated is yes or partial.")
        return value

    @field_validator("non_claims_text")
    @classmethod
    def non_claims_text_required_when_present(
        cls, value: str | None, info: ValidationInfo
    ) -> str | None:
        non_claims_stated = info.data.get("non_claims_stated")
        if non_claims_stated in {TernaryCode.YES, TernaryCode.PARTIAL} and not value:
            raise ValueError(
                "non_claims_text is required when non_claims_stated is yes or partial."
            )
        return value
