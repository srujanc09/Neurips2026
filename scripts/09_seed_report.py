"""Build seed-audit authoring reports and optional blank templates."""

from __future__ import annotations

import argparse
from pathlib import Path

from ceas.authoring.seed_audit import (
    render_seed_report_markdown,
    score_seed_audit,
    write_seed_template_csv,
)
from ceas.constants import DEFAULT_OUTPUT_DIR, DEFAULT_SEED_AUDIT_PATH, DEFAULT_SEED_TEMPLATE_PATH
from ceas.utils.io import write_json, write_text
from ceas.validation.audit_validator import assert_audit_valid


def main() -> None:
    parser = argparse.ArgumentParser(description="Report seed-audit authoring readiness.")
    parser.add_argument("audit_path", nargs="?", type=Path, default=DEFAULT_SEED_AUDIT_PATH)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument(
        "--write-template",
        type=Path,
        nargs="?",
        const=DEFAULT_SEED_TEMPLATE_PATH,
        default=None,
        help=(
            "Write a six-row blank template. Defaults to data/audit/audit_seed_template.csv "
            "when provided without a path."
        ),
    )
    parser.add_argument(
        "--default-template",
        action="store_true",
        help="Write data/audit/audit_seed_template.csv before reporting.",
    )
    args = parser.parse_args()

    if args.default_template:
        write_seed_template_csv(DEFAULT_SEED_TEMPLATE_PATH)
    if args.write_template is not None:
        write_seed_template_csv(args.write_template)

    records = assert_audit_valid(args.audit_path)
    report = score_seed_audit(records)
    write_json(args.output_dir / "seed_audit_report.json", report.to_dict())
    write_text(args.output_dir / "seed_audit_report.md", render_seed_report_markdown(report))
    print(
        "Seed audit ready for go/no-go review: "
        f"{report.ready_for_go_no_go_review}. "
        f"Missing requirements: {len(report.missing_requirements)}."
    )


if __name__ == "__main__":
    main()
