"""Validate BibTeX and source-note citation files."""

from __future__ import annotations

import argparse
from pathlib import Path

from ceas.utils.io import write_json
from ceas.validation.citation_validator import validate_citations


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate citation metadata.")
    parser.add_argument("--bib", type=Path, default=Path("data/citations/sources.bib"))
    parser.add_argument(
        "--source-notes",
        type=Path,
        default=Path("data/citations/source_notes.yml"),
    )
    parser.add_argument("--report", type=Path, default=Path("outputs/citation_validation.json"))
    args = parser.parse_args()

    report = validate_citations(args.bib, args.source_notes)
    write_json(args.report, report.to_dict())
    if report.errors:
        raise SystemExit("; ".join(report.errors))
    print(
        f"Validated {report.n_bib_entries} BibTeX entrie(s) and "
        f"{report.n_source_notes} source note(s)."
    )


if __name__ == "__main__":
    main()
