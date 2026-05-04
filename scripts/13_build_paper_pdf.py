"""Build the paper PDF with an available TeX engine."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def find_tex_engine() -> str | None:
    """Return the preferred available TeX engine."""

    if shutil.which("tectonic") is not None:
        return "tectonic"
    if shutil.which("latexmk") is not None:
        return "latexmk"
    return None


def build_paper_pdf(
    paper_dir: Path = Path("paper"),
    build_dir: Path = Path("paper/build"),
    engine: str | None = None,
) -> int:
    """Build the paper PDF and return a process-style exit code."""

    paper_dir = paper_dir.resolve()
    build_dir = build_dir.resolve()
    selected_engine = engine or find_tex_engine()
    if selected_engine is None:
        print(
            "No supported TeX engine found. Install tectonic or latexmk, then rerun "
            "`make paper-pdf`.",
            file=sys.stderr,
        )
        return 2

    main_tex = paper_dir / "main.tex"
    if not main_tex.exists():
        print(f"Paper entrypoint not found: {main_tex}", file=sys.stderr)
        return 2

    build_dir.mkdir(parents=True, exist_ok=True)
    if selected_engine == "tectonic":
        command = [
            "tectonic",
            "--outdir",
            str(build_dir),
            main_tex.name,
        ]
    elif selected_engine == "latexmk":
        command = [
            "latexmk",
            "-pdf",
            "-interaction=nonstopmode",
            "-halt-on-error",
            f"-outdir={build_dir}",
            main_tex.name,
        ]
    else:
        print(f"Unsupported TeX engine: {selected_engine}", file=sys.stderr)
        return 2

    completed = subprocess.run(command, check=False, cwd=paper_dir)
    return completed.returncode


def main() -> None:
    parser = argparse.ArgumentParser(description="Build paper/main.tex as a PDF.")
    parser.add_argument("--paper-dir", type=Path, default=Path("paper"))
    parser.add_argument("--build-dir", type=Path, default=Path("paper/build"))
    parser.add_argument("--engine", choices=["tectonic", "latexmk"], default=None)
    args = parser.parse_args()

    raise SystemExit(
        build_paper_pdf(paper_dir=args.paper_dir, build_dir=args.build_dir, engine=args.engine)
    )


if __name__ == "__main__":
    main()
