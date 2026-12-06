"""Tests for command-line file handling and YAML output."""

from pathlib import Path

from config_translator.cli import main

EXPECTED_YAML = "PORT: 8080.0\n"
SUCCESS_CODE = 0
ERROR_CODE = 1


def test_cli_writes_yaml(tmp_path: Path) -> None:
    """Read a source file and write the resulting YAML."""
    source = tmp_path / "input.conf"
    output = tmp_path / "output.yaml"
    source.write_text("PORT: 8080.0\n", encoding="utf-8")
    result = main(["--input", str(source), "--output", str(output)])
    assert result == SUCCESS_CODE
    assert output.read_text(encoding="utf-8") == EXPECTED_YAML


def test_cli_reports_syntax_errors(tmp_path: Path, capsys) -> None:
    """Report syntax errors and return a nonzero exit code."""
    source = tmp_path / "input.conf"
    output = tmp_path / "output.yaml"
    source.write_text("port: 1.0", encoding="utf-8")
    result = main(["--input", str(source), "--output", str(output)])
    captured = capsys.readouterr()
    assert result == ERROR_CODE
    assert "синтаксическая ошибка" in captured.err
    assert not output.exists()
