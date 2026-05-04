"""Compute optional inter-coder agreement."""

from __future__ import annotations

import argparse
from pathlib import Path

from ceas.analysis.agreement import compute_alignment_agreement
from ceas.constants import DEFAULT_AUDIT_PATH, DEFAULT_OUTPUT_DIR
from ceas.utils.io import write_json
from ceas.validation.audit_validator import assert_audit_valid


def main() -> None:
    parser = argparse.ArgumentParser(description="Compute optional inter-coder agreement.")
    parser.add_argument("audit_path", nargs="?", type=Path, default=DEFAULT_AUDIT_PATH)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    args = parser.parse_args()

    records = assert_audit_valid(args.audit_path)
    result = compute_alignment_agreement(records)
    write_json(args.output_dir / "agreement.json", result.to_dict())
    print(result.message)


if __name__ == "__main__":
    main()
