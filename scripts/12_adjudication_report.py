"""Build the author adjudication report."""

from __future__ import annotations

import argparse
from pathlib import Path

from ceas.constants import DEFAULT_ADJUDICATION_PATH, DEFAULT_AUDIT_PATH, DEFAULT_OUTPUT_DIR
from ceas.review.adjudication import write_adjudication_outputs


def main() -> None:
    parser = argparse.ArgumentParser(description="Build adjudication report outputs.")
    parser.add_argument("--audit-path", type=Path, default=DEFAULT_AUDIT_PATH)
    parser.add_argument(
        "--adjudication-path",
        type=Path,
        default=DEFAULT_ADJUDICATION_PATH,
    )
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument(
        "--write-template",
        action="store_true",
        help="Rewrite the adjudication CSV as a pending template.",
    )
    args = parser.parse_args()

    report = write_adjudication_outputs(
        audit_path=args.audit_path,
        adjudication_path=args.adjudication_path,
        output_dir=args.output_dir,
        write_template=args.write_template,
    )
    print(
        "Adjudication report: "
        f"{report.n_adjudication_records} review row(s), "
        f"{len(report.pending_record_ids)} pending, "
        f"final_freeze_ready={report.final_freeze_ready}."
    )


if __name__ == "__main__":
    main()
