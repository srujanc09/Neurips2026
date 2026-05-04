"""Render paper tables from validated audit data."""

from __future__ import annotations

import argparse
from pathlib import Path

from ceas.constants import DEFAULT_AUDIT_PATH, DEFAULT_BEFORE_AFTER_PATH, DEFAULT_OUTPUT_DIR
from ceas.rendering.tables import write_all_tables
from ceas.validation.audit_validator import assert_audit_valid


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Markdown and LaTeX tables.")
    parser.add_argument("audit_path", nargs="?", type=Path, default=DEFAULT_AUDIT_PATH)
    parser.add_argument("--before-after", type=Path, default=DEFAULT_BEFORE_AFTER_PATH)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR / "tables")
    args = parser.parse_args()

    records = assert_audit_valid(args.audit_path)
    written = write_all_tables(records, args.before_after, args.output_dir)
    print(f"Wrote {len(written)} table file(s).")


if __name__ == "__main__":
    main()
