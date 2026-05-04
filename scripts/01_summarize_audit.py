"""Summarize a validated audit CSV."""

from __future__ import annotations

import argparse
from pathlib import Path

from ceas.analysis.summaries import render_summary_markdown, summarize_audit
from ceas.constants import DEFAULT_AUDIT_PATH, DEFAULT_OUTPUT_DIR
from ceas.utils.io import write_json, write_text
from ceas.validation.audit_validator import assert_audit_valid


def main() -> None:
    parser = argparse.ArgumentParser(description="Summarize an audit CSV.")
    parser.add_argument("audit_path", nargs="?", type=Path, default=DEFAULT_AUDIT_PATH)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    args = parser.parse_args()

    records = assert_audit_valid(args.audit_path)
    summary = summarize_audit(records)
    write_json(args.output_dir / "audit_summary.json", summary.to_dict())
    write_text(args.output_dir / "audit_summary.md", render_summary_markdown(summary))
    print(f"Wrote summary for {summary.n_records} audit record(s).")


if __name__ == "__main__":
    main()
