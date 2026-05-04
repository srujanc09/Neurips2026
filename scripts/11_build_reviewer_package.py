"""Build the reviewer and author handoff package."""

from __future__ import annotations

import argparse
from pathlib import Path

from ceas.constants import DEFAULT_ADJUDICATION_PATH, DEFAULT_AUDIT_PATH, DEFAULT_OUTPUT_DIR
from ceas.review.package import build_reviewer_package


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the reviewer package.")
    parser.add_argument("--audit-path", type=Path, default=DEFAULT_AUDIT_PATH)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR / "reviewer_package")
    parser.add_argument("--source-output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument(
        "--adjudication-path",
        type=Path,
        default=DEFAULT_ADJUDICATION_PATH,
    )
    parser.add_argument("--bib", type=Path, default=Path("data/citations/sources.bib"))
    parser.add_argument(
        "--source-notes",
        type=Path,
        default=Path("data/citations/source_notes.yml"),
    )
    args = parser.parse_args()

    manifest = build_reviewer_package(
        audit_path=args.audit_path,
        output_dir=args.output_dir,
        source_output_dir=args.source_output_dir,
        adjudication_path=args.adjudication_path,
        bib_path=args.bib,
        source_notes_path=args.source_notes,
    )
    print(
        "Built reviewer package: "
        f"{manifest['n_records']} record(s), "
        f"{len(manifest['provisional_records'])} provisional record(s)."
    )


if __name__ == "__main__":
    main()
