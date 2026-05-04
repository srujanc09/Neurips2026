"""CSV loading and schema validation for the paper mini-audit."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
from pydantic import ValidationError

from ceas.exceptions import AuditValidationError
from ceas.schemas.audit_record import AuditRecord

ValidationErrorRecord = dict[str, Any]


def load_audit_csv(path: Path) -> pd.DataFrame:
    """Load an audit CSV from disk."""

    if not path.exists():
        raise FileNotFoundError(f"Audit file not found: {path}")
    return pd.read_csv(path)


def _clean_cell(value: object) -> object:
    if pd.isna(value):
        return None
    return value


def validate_audit_records(
    df: pd.DataFrame,
) -> tuple[list[AuditRecord], list[ValidationErrorRecord]]:
    """Validate audit records and return valid records plus row-level errors."""

    records: list[AuditRecord] = []
    errors: list[ValidationErrorRecord] = []

    for idx, row in df.iterrows():
        payload = {column: _clean_cell(value) for column, value in row.to_dict().items()}
        try:
            records.append(AuditRecord.model_validate(payload))
        except ValidationError as exc:
            errors.append(
                {
                    "row_index": int(idx),
                    "record_id": payload.get("record_id"),
                    "errors": exc.errors(),
                }
            )

    return records, errors


def assert_audit_valid(path: Path) -> list[AuditRecord]:
    """Load and validate an audit CSV, raising on any row-level errors."""

    df = load_audit_csv(path)
    records, errors = validate_audit_records(df)
    if errors:
        raise AuditValidationError(
            f"Audit validation failed with {len(errors)} row error(s): {errors}"
        )
    return records
