"""Validate a structured audit CSV."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from ceas.constants import DEFAULT_AUDIT_PATH
from ceas.validation.audit_validator import load_audit_csv, validate_audit_records


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate an audit CSV.")
    parser.add_argument("audit_path", nargs="?", type=Path, default=DEFAULT_AUDIT_PATH)
    parser.add_argument(
        "--report",
        type=Path,
        default=Path("data/audit/audit_validation_report.json"),
        help="Path for the validation report JSON.",
    )
    args = parser.parse_args()

    df = load_audit_csv(args.audit_path)
    records, errors = validate_audit_records(df)
    report = {
        "audit_path": str(args.audit_path),
        "valid_records": len(records),
        "row_errors": errors,
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if errors:
        raise SystemExit(f"Audit validation failed with {len(errors)} row error(s).")
    print(f"Validated {len(records)} audit record(s).")


if __name__ == "__main__":
    main()
