"""CLI smoke tests: the tool runs and the sample IR validates through the CLI."""

from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from code_convertion.cli import app

runner = CliRunner()
REPO_ROOT = Path(__file__).resolve().parents[1]
SAMPLE = REPO_ROOT / "schemas" / "examples" / "greeting_service.ir.json"


def test_version_runs() -> None:
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert "code-convertion" in result.stdout


def test_validate_ir_accepts_sample() -> None:
    result = runner.invoke(app, ["validate-ir", str(SAMPLE)])
    assert result.exit_code == 0, result.stdout
    assert "VALID" in result.stdout


def test_convert_is_not_yet_implemented() -> None:
    result = runner.invoke(app, ["convert", str(REPO_ROOT)])
    assert result.exit_code == 3
    assert "not yet implemented" in result.stdout


def test_validate_ir_rejects_malformed_json(tmp_path: Path) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text("{ not json", encoding="utf-8")
    result = runner.invoke(app, ["validate-ir", str(bad)])
    assert result.exit_code == 1
    assert "INVALID" in result.stdout
