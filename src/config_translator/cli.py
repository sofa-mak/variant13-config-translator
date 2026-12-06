"""Command-line interface for file-to-file configuration translation."""

import argparse
import sys
from pathlib import Path

from .errors import ConfigError
from .evaluator import translate_statements
from .parser import parse_source
from .yaml_writer import render_yaml

EXIT_SUCCESS = 0
EXIT_FAILURE = 1


def build_argument_parser() -> argparse.ArgumentParser:
    """Create the required input and output command-line options."""
    parser = argparse.ArgumentParser(
        description=(
            "Перевод учебного конфигурационного языка варианта 13 в YAML."
        )
    )
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        required=True,
        help="Входной файл",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        required=True,
        help="Выходной YAML-файл",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Read, translate, and write files; return a process exit code."""
    arguments = build_argument_parser().parse_args(argv)
    try:
        source = arguments.input.read_text(encoding="utf-8")
        statements = parse_source(source)
        configuration = translate_statements(statements)
        output = render_yaml(configuration)
        arguments.output.write_text(output, encoding="utf-8")
    except (OSError, ConfigError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return EXIT_FAILURE
    return EXIT_SUCCESS
