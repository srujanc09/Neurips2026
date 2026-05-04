"""Validation helpers for BibTeX citation metadata."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import bibtexparser

from ceas.schemas.citation_record import CitationRecord
from ceas.utils.io import read_yaml


@dataclass(frozen=True)
class CitationValidationReport:
    """Validation result for citation files."""

    bib_path: str
    n_bib_entries: int
    n_source_notes: int
    errors: list[str]

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-serializable report."""

        return asdict(self)


def load_bibtex_keys(path: Path) -> set[str]:
    """Load citation keys from a BibTeX file."""

    if not path.exists():
        raise FileNotFoundError(f"BibTeX file not found: {path}")
    with path.open(encoding="utf-8") as handle:
        database = bibtexparser.load(handle)
    keys: set[str] = set()
    for entry in database.entries:
        key = entry.get("ID")
        if key:
            keys.add(str(key))
    return keys


def load_source_notes(path: Path) -> list[CitationRecord]:
    """Load optional citation source notes from YAML."""

    if not path.exists():
        raise FileNotFoundError(f"Source notes file not found: {path}")
    payload = read_yaml(path) or {}
    raw_notes: Any = payload.get("notes", payload) if isinstance(payload, dict) else payload
    if raw_notes is None:
        return []
    if not isinstance(raw_notes, list):
        raise ValueError("Source notes YAML must contain a list or a 'notes' list.")
    return [CitationRecord.model_validate(item) for item in raw_notes]


def validate_citations(
    bib_path: Path, source_notes_path: Path | None = None
) -> CitationValidationReport:
    """Validate BibTeX keys and optional source-note references."""

    errors: list[str] = []
    keys = load_bibtex_keys(bib_path)
    notes: list[CitationRecord] = []
    if source_notes_path is not None:
        notes = load_source_notes(source_notes_path)
        for note in notes:
            if note.citation_key not in keys:
                errors.append(f"Source note references missing BibTeX key: {note.citation_key}")

    return CitationValidationReport(
        bib_path=str(bib_path),
        n_bib_entries=len(keys),
        n_source_notes=len(notes),
        errors=errors,
    )
