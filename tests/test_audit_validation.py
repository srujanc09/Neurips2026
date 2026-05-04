from pathlib import Path

import pandas as pd
import pytest

from ceas.constants import AUDIT_COLUMNS
from ceas.exceptions import AuditValidationError
from ceas.validation.audit_validator import (
    assert_audit_valid,
    load_audit_csv,
    validate_audit_records,
)


def test_valid_audit_fixture_loads() -> None:
    records = assert_audit_valid(Path("tests/fixtures/tiny_audit_valid.csv"))
    assert len(records) == 4
    assert records[0].record_id == "r1"


def test_invalid_audit_returns_row_errors() -> None:
    df = load_audit_csv(Path("tests/fixtures/tiny_audit_invalid.csv"))
    records, errors = validate_audit_records(df)

    assert records == []
    assert len(errors) == 3
    assert errors[0]["row_index"] == 0
    assert errors[0]["record_id"] == "bad1"
    assert errors[0]["errors"]


def test_assert_invalid_audit_raises_clear_error() -> None:
    with pytest.raises(AuditValidationError, match="Audit validation failed"):
        assert_audit_valid(Path("tests/fixtures/tiny_audit_invalid.csv"))


def test_missing_file_raises_clear_error() -> None:
    with pytest.raises(FileNotFoundError, match="Audit file not found"):
        assert_audit_valid(Path("tests/fixtures/does_not_exist.csv"))


def test_empty_header_only_audit_is_valid() -> None:
    df = pd.DataFrame(columns=list(AUDIT_COLUMNS))
    records, errors = validate_audit_records(df)

    assert records == []
    assert errors == []
