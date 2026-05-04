from pathlib import Path

import pytest

from ceas.validation.citation_validator import load_bibtex_keys, validate_citations


def test_empty_bibtex_file_is_valid(tmp_path: Path) -> None:
    bib_path = tmp_path / "sources.bib"
    notes_path = tmp_path / "source_notes.yml"
    bib_path.write_text("", encoding="utf-8")
    notes_path.write_text("notes: []\n", encoding="utf-8")

    report = validate_citations(bib_path, notes_path)

    assert report.n_bib_entries == 0
    assert report.n_source_notes == 0
    assert report.errors == []


def test_bibtex_keys_load_from_fixture(tmp_path: Path) -> None:
    bib_path = tmp_path / "sources.bib"
    bib_path.write_text(
        "@article{example2026, title={Example}, author={Author}, year={2026}}\n",
        encoding="utf-8",
    )

    assert load_bibtex_keys(bib_path) == {"example2026"}


def test_source_note_missing_key_reports_error(tmp_path: Path) -> None:
    bib_path = tmp_path / "sources.bib"
    notes_path = tmp_path / "source_notes.yml"
    bib_path.write_text("", encoding="utf-8")
    notes_path.write_text(
        "notes:\n  - citation_key: missing2026\n    note: Missing key.\n",
        encoding="utf-8",
    )

    report = validate_citations(bib_path, notes_path)

    assert report.errors == ["Source note references missing BibTeX key: missing2026"]


def test_missing_bibtex_file_raises() -> None:
    with pytest.raises(FileNotFoundError):
        load_bibtex_keys(Path("does-not-exist.bib"))
