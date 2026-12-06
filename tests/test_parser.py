"""Tests for the syntax of the variant 13 language."""

import pytest

from config_translator.errors import ConfigSyntaxError
from config_translator.parser import parse_source

EXPECTED_DECLARATIONS = [("PORT", 8080.5), ("RATE", 0.75)]
EXPECTED_COMMENT_RESULT = [("PORT", 1.5)]
EXPECTED_ONE = 1
EXPECTED_SIX = 6


def test_parses_empty_source() -> None:
    """Accept an empty source file."""
    assert parse_source("") == []


def test_parses_decimal_declarations() -> None:
    """Parse decimal values and uppercase names."""
    source = "PORT: 8080.5\nRATE: .75\n"
    assert parse_source(source) == EXPECTED_DECLARATIONS


def test_ignores_comments() -> None:
    """Ignore full-line and trailing comments."""
    source = "\\ comment\nPORT: 1.5 \\ inline\n"
    assert parse_source(source) == EXPECTED_COMMENT_RESULT


def test_parses_nested_arrays() -> None:
    """Parse nested arrays and expressions."""
    source = "DATA: (1.0, (2.0, 3.0), ^[+ 4 5])"
    assert len(parse_source(source)) == EXPECTED_ONE


def test_parses_all_operations() -> None:
    """Parse all six supported operations."""
    source = (
        "SUM: ^[+ 1 2]\n"
        "DIFF: ^[- 4 2]\n"
        "PRODUCT: ^[* 2 3]\n"
        "QUOTIENT: ^[/ 8 2]\n"
        "POWER: ^[pow() 2 3]\n"
        "SIZE: ^[len() (1.0, 2.0)]\n"
    )
    assert len(parse_source(source)) == EXPECTED_SIX


def test_parses_multiline_constructs() -> None:
    """Allow line breaks inside arrays and expressions."""
    source = "DATA: (\n 1.0,\n ^[+ 2 3]\n)\n"
    assert len(parse_source(source)) == EXPECTED_ONE


@pytest.mark.parametrize(
    "source",
    [
        "port: 1.0",
        "PORT: 1",
        "DATA: (1.0 2.0)",
        "DATA: ()",
        "TOTAL: ^[+ 1]",
        "TOTAL: ^[+ 1 2",
    ],
)
def test_rejects_invalid_syntax(source: str) -> None:
    """Reject invalid declarations and expressions."""
    with pytest.raises(ConfigSyntaxError):
        parse_source(source)
