from pathlib import Path

from typer.testing import CliRunner

from ceas.cli.main import app


def test_cli_validate_success() -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["validate", "tests/fixtures/tiny_audit_valid.csv"])

    assert result.exit_code == 0
    assert "Validated 4 audit record" in result.stdout


def test_cli_summarize_success() -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["summarize", "tests/fixtures/tiny_audit_valid.csv"])

    assert result.exit_code == 0
    assert "Audit Summary" in result.stdout


def test_cli_validate_failure() -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["validate", "tests/fixtures/tiny_audit_invalid.csv"])

    assert result.exit_code != 0


def test_cli_agreement_reports_not_available() -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["agreement", "tests/fixtures/tiny_audit_valid.csv"])

    assert result.exit_code == 0
    assert "not available" in result.stdout


def test_cli_gate_report_success() -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["gate-report", "tests/fixtures/tiny_audit_valid.csv"])

    assert result.exit_code == 0
    assert "Seed gate passed" in result.stdout


def test_cli_seed_report_success() -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["seed-report", "data/audit/audit_seed.csv"])

    assert result.exit_code == 0
    assert "Ready for go/no-go review: True" in result.stdout


def test_cli_adjudication_report_success(tmp_path: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(
        app,
        [
            "adjudication-report",
            "--audit-path",
            "data/audit/audit_main.csv",
            "--adjudication-path",
            "data/audit/audit_adjudication.csv",
            "--output-dir",
            str(tmp_path),
        ],
    )

    assert result.exit_code == 0
    assert "Adjudication Report" in result.stdout
    assert "Final freeze ready: True" in result.stdout


def test_cli_default_path_exists() -> None:
    assert Path("data/audit/audit_main.csv").exists()
