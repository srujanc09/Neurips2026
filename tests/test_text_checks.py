import pytest

from ceas.validation.text_checks import assert_neutral_generated_text, find_promotional_language


def test_find_promotional_language() -> None:
    matches = find_promotional_language("This clearly proves a revolutionary result.")

    assert matches == ["clearly proves", "revolutionary"]


def test_neutral_text_passes() -> None:
    assert_neutral_generated_text("The audit summary reports counts from coded records.")


def test_promotional_text_raises() -> None:
    with pytest.raises(ValueError, match="promotional language"):
        assert_neutral_generated_text("This is a game-changing audit.")
