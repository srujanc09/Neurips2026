"""Small file IO helpers."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml


def ensure_parent(path: Path) -> None:
    """Create the parent directory for a file path."""

    path.parent.mkdir(parents=True, exist_ok=True)


def write_text(path: Path, content: str) -> None:
    """Write text after ensuring the parent directory exists."""

    ensure_parent(path)
    path.write_text(content, encoding="utf-8")


def write_json(path: Path, payload: object) -> None:
    """Write deterministic JSON."""

    ensure_parent(path)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def read_yaml(path: Path) -> Any:
    """Read YAML from a file."""

    with path.open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)
