"""Path helpers for scripts and CLIs."""

from pathlib import Path


def project_root() -> Path:
    """Return the repository root when called from the checked-out project."""

    return Path(__file__).resolve().parents[3]
