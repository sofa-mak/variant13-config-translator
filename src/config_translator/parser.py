"""Parse the variant 13 language by using the Lark parser generator."""

from pathlib import Path

from lark import Lark, Transformer
from lark.exceptions import UnexpectedInput

from .errors import ConfigSyntaxError
from .nodes import Operation, Reference

GRAMMAR_PATH = Path(__file__).with_name("grammar.lark")
PARSER = Lark.open(str(GRAMMAR_PATH), parser="lalr", start="start")


class AstBuilder(Transformer):
    """Convert a Lark parse tree into declarations and syntax nodes."""

    def start(self, items: list[object]) -> list[tuple[str, object]]:
        """Return all top-level constant declarations."""
        return list(items)

    def statement(self, items: list[object]) -> tuple[str, object]:
        """Build a constant declaration from its name and value."""
        return str(items[0]), items[1]

    def decimal(self, items: list[object]) -> float:
        """Convert a decimal token to a Python float."""
        return float(items[0])

    def integer(self, items: list[object]) -> int:
        """Convert an integer expression operand to a Python int."""
        return int(items[0])

    def array(self, items: list[object]) -> list[object]:
        """Build an array from its parsed values."""
        return list(items)

    def const_expr(self, items: list[object]) -> object:
        """Return the expression enclosed by the compile-time markers."""
        return items[0]

    def reference(self, items: list[object]) -> Reference:
        """Build a reference to a constant name."""
        return Reference(str(items[0]))

    def _operation(self, name: str, items: list[object]) -> Operation:
        """Build an unevaluated operation node."""
        return Operation(name, tuple(items))

    def add(self, items: list[object]) -> Operation:
        """Build a prefix addition node."""
        return self._operation("+", items)

    def subtract(self, items: list[object]) -> Operation:
        """Build a prefix subtraction node."""
        return self._operation("-", items)

    def multiply(self, items: list[object]) -> Operation:
        """Build a prefix multiplication node."""
        return self._operation("*", items)

    def divide(self, items: list[object]) -> Operation:
        """Build a prefix division node."""
        return self._operation("/", items)

    def power(self, items: list[object]) -> Operation:
        """Build a power function node."""
        return self._operation("pow()", items)

    def length(self, items: list[object]) -> Operation:
        """Build an array length function node."""
        return self._operation("len()", items)


def parse_source(source: str) -> list[tuple[str, object]]:
    """Parse source text and report syntax errors with their locations."""
    try:
        tree = PARSER.parse(source)
    except UnexpectedInput as error:
        context = error.get_context(source).strip()
        location = f"Строка {error.line}, столбец {error.column}"
        message = f"{location}: синтаксическая ошибка.\n{context}"
        raise ConfigSyntaxError(message) from error
    return AstBuilder().transform(tree)