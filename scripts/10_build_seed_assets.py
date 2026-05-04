"""Build the seed-audit-specific reviewer package."""

from __future__ import annotations

import argparse
from pathlib import Path

from ceas.authoring.seed_assets import build_seed_assets
from ceas.constants import (
    DEFAULT_BEFORE_AFTER_PATH,
    DEFAULT_CEAS_EXAMPLES_PATH,
    DEFAULT_SEED_AUDIT_PATH,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build seed-audit outputs.")
    parser.add_argument("--audit-path", type=Path, default=DEFAULT_SEED_AUDIT_PATH)
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/seed"))
    parser.add_argument("--ceas-examples", type=Path, default=DEFAULT_CEAS_EXAMPLES_PATH)
    parser.add_argument("--before-after", type=Path, default=DEFAULT_BEFORE_AFTER_PATH)
    parser.add_argument("--bib", type=Path, default=Path("data/citations/sources.bib"))
    parser.add_argument(
        "--source-notes",
        type=Path,
        default=Path("data/citations/source_notes.yml"),
    )
    args = parser.parse_args()

    report = build_seed_assets(
        audit_path=args.audit_path,
        output_dir=args.output_dir,
        ceas_examples_path=args.ceas_examples,
        before_after_path=args.before_after,
        bib_path=args.bib,
        source_notes_path=args.source_notes,
    )
    print(
        "Built seed assets: "
        f"{report['n_records']} record(s), "
        f"ready={report['seed_ready_for_go_no_go_review']}, "
        f"{len(report['seed_missing_requirements'])} missing requirement(s)."
    )


if __name__ == "__main__":
    main()
