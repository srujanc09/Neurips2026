"""Schemas for citation metadata notes."""

from pydantic import BaseModel, Field


class CitationRecord(BaseModel):
    """A lightweight note associated with a verified BibTeX key."""

    citation_key: str = Field(min_length=1)
    note: str | None = None
    source_type: str | None = None
