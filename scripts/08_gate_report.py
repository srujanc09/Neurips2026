"""Score seed and main audit go/no-go gates."""

from __future__ import annotations

import argparse
from pathlib import Path

from ceas.analysis.scoring import render_gate_report_markdown, score_audit_gates
from ceas.constants import DEFAULT_AUDIT_PATH, DEFAULT_OUTPUT_DIR
from ceas.utils.io import write_json, write_text
from ceas.validation.audit_validator import assert_audit_valid


def main() -> None:
    parser = argparse.ArgumentParser(description="Score audit go/no-go gates.")
    parser.add_argument("audit_path", nargs="?", type=Path, default=DEFAULT_AUDIT_PATH)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    args = parser.parse_args()

    records = assert_audit_valid(args.audit_path)
    report = score_audit_gates(records)
    write_json(args.output_dir / "gate_report.json", report.to_dict())
    write_text(args.output_dir / "gate_report.md", render_gate_report_markdown(report))
    print(
        f"Seed gate passed: {report.seed_gate_passed}; main gate passed: {report.main_gate_passed}."
    )


if __name__ == "__main__":
    main()
