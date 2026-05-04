"""Schemas for CEAS worked examples."""

from pydantic import BaseModel, Field


class CeasRecord(BaseModel):
    """A rendered Claim-Evidence Alignment Statement example."""

    example_id: str = Field(min_length=1)
    domain: str = Field(min_length=1)
    original_claim: str = Field(min_length=1)
    aligned_claim: str = Field(min_length=1)
    evidence: str = Field(min_length=1)
    scope: str = Field(min_length=1)
    non_claims: str = Field(min_length=1)


class BeforeAfterClaimRecord(BaseModel):
    """A compact before/after row for paper tables."""

    example_id: str = Field(min_length=1)
    original_claim: str = Field(min_length=1)
    aligned_claim: str = Field(min_length=1)
    evidence: str = Field(min_length=1)
    scope: str = Field(min_length=1)
    non_claims: str = Field(min_length=1)
