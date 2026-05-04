"""Project-specific exception types."""


class CeasError(Exception):
    """Base exception for CEAS workflow errors."""


class AuditValidationError(CeasError, ValueError):
    """Raised when a structured audit file fails validation."""
