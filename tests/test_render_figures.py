from pathlib import Path

from ceas.rendering.figures import write_all_figures
from ceas.validation.audit_validator import assert_audit_valid


def test_write_all_figures_creates_nonempty_files(tmp_path: Path) -> None:
    records = assert_audit_valid(Path("tests/fixtures/tiny_audit_valid.csv"))
    written = write_all_figures(records, tmp_path)

    assert len(written) == 8
    assert all(path.exists() for path in written)
    assert all(path.stat().st_size > 0 for path in written)
