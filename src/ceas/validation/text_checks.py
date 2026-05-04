"""Text checks for neutral generated summaries."""

from __future__ import annotations

PROMOTIONAL_TERMS: tuple[str, ...] = (
    "clearly proves",
    "groundbreaking",
    "revolutionary",
    "undeniable",
    "game-changing",
    "10/10",
)


def find_promotional_language(text: str) -> list[str]:
    """Return promotional phrases found in text, case-insensitively."""

    lower_text = text.lower()
    return [term for term in PROMOTIONAL_TERMS if term in lower_text]


def assert_neutral_generated_text(text: str) -> None:
    """Raise if generated text contains promotional language."""

    matches = find_promotional_language(text)
    if matches:
        joined = ", ".join(matches)
        raise ValueError(f"Generated text contains promotional language: {joined}")
