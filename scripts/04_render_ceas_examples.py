"""Render CEAS example Markdown files."""

from __future__ import annotations

import argparse
from pathlib import Path

from ceas.constants import DEFAULT_CEAS_EXAMPLES_PATH, DEFAULT_OUTPUT_DIR
from ceas.rendering.ceas_template import render_ceas_examples


def main() -> None:
    parser = argparse.ArgumentParser(description="Render CEAS examples.")
    parser.add_argument("examples_path", nargs="?", type=Path, default=DEFAULT_CEAS_EXAMPLES_PATH)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR / "ceas_examples")
    args = parser.parse_args()

    written = render_ceas_examples(args.examples_path, args.output_dir)
    print(f"Wrote {len(written)} CEAS example file(s).")


if __name__ == "__main__":
    main()
