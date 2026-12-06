"""Tests for constant evaluation and expression processing."""

import pytest

from config_translator.errors import EvaluationError
from config_translator.evaluator import translate_statements
from config_translator.parser import parse_source

EXPECTED_ARITHMETIC = {
    "ADD": 10,
    "SUB": 6,
    "MUL": 8,
    "DIV": 4,
}
EXPECTED_NESTED = {"DATA": [1.0, [2.0, 7]]}
EXPECTED_POWER = 8
EXPECTED_LENGTH = 3
EXPECTED_TOTAL = 11
EXPECTED_FORWARD = 3.0
EXPECTED_NESTED_EXPRESSION = 7


def translate(source: str) -> dict[str, object]:
    """Parse and evaluate a complete configuration."""
    statements = parse_source(source)
    return translate_statements(statements)


def test_evaluates_arithmetic() -> None:
    """Evaluate all four arithmetic operations."""
    source = "ADD: ^[+ 8 2]\nSUB: ^[- 8 2]\nMUL: ^[* 4 2]\nDIV: ^[/ 8 2]\n"
    assert translate(source) == EXPECTED_ARITHMETIC


def test_evaluates_functions_and_references() -> None:
    """Evaluate power, length, and constant references."""
    source = (
        "BASE: 2.0\n"
        "VALUES: (1.0, 2.0, 3.0)\n"
        "POWER: ^[pow() BASE 3]\n"
        "COUNT: ^[len() VALUES]\n"
        "TOTAL: ^[+ POWER COUNT]\n"
    )
    result = translate(source)
    assert result["POWER"] == EXPECTED_POWER
    assert result["COUNT"] == EXPECTED_LENGTH
    assert result["TOTAL"] == EXPECTED_TOTAL


def test_evaluates_nested_values() -> None:
    """Resolve expressions inside nested arrays."""
    source = "DATA: (1.0, (2.0, ^[+ 3 4]))"
    assert translate(source) == EXPECTED_NESTED


def test_reports_division_by_zero() -> None:
    """Reject division by zero."""
    with pytest.raises(
        EvaluationError,
        match="Деление на ноль",
    ):
        translate("VALUE: ^[/ 1 0]")


def test_reports_unknown_reference() -> None:
    """Reject an unknown constant."""
    with pytest.raises(
        EvaluationError,
        match="Неизвестная константа",
    ):
        translate("VALUE: ^[+ MISSING 1]")


def test_reports_duplicate_declaration() -> None:
    """Reject duplicate constant declarations."""
    source = "VALUE: 1.0\nVALUE: 2.0"
    with pytest.raises(
        EvaluationError,
        match="объявлена повторно",
    ):
        translate(source)


def test_len_requires_array() -> None:
    """Reject a scalar argument passed to len."""
    with pytest.raises(
        EvaluationError,
        match="принимает массив",
    ):
        translate("VALUE: ^[len() 1]")


def test_arithmetic_requires_numbers() -> None:
    """Reject arrays used as arithmetic operands."""
    source = "VALUE: ^[+ (1.0, 2.0) 3]"
    with pytest.raises(
        EvaluationError,
        match="только числа",
    ):
        translate(source)


def test_rejects_complex_power_result() -> None:
    """Reject unsupported complex power results."""
    source = "VALUE: ^[pow() ^[- 0 2] .5]"
    with pytest.raises(
        EvaluationError,
        match="Комплексный результат",
    ):
        translate(source)


def test_resolves_forward_references() -> None:
    """Resolve a constant declared after its use."""
    source = "TOTAL: ^[+ BASE 1]\nBASE: 2.0"
    result = translate(source)
    assert result["TOTAL"] == EXPECTED_FORWARD


def test_reports_circular_references() -> None:
    """Reject circular constant dependencies."""
    source = "FIRST: ^[+ SECOND 1]\nSECOND: ^[+ FIRST 1]"
    with pytest.raises(
        EvaluationError,
        match="циклическая ссылка",
    ):
        translate(source)


def test_evaluates_nested_prefix_expressions() -> None:
    """Evaluate an operation nested inside another operation."""
    result = translate("RESULT: ^[+ 1 * 2 3]")
    assert result["RESULT"] == EXPECTED_NESTED_EXPRESSION
