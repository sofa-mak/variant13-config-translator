"""Evaluate compile-time expressions and resolve constant references."""

import operator
from collections.abc import Callable

from .errors import EvaluationError
from .nodes import Operation, Reference

BINARY_ARITY = 2
UNARY_ARITY = 1
BINARY_OPERATORS: dict[str, Callable[[object, object], object]] = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.truediv,
    "pow()": operator.pow,
}


class ConstantResolver:
    """Resolve declarations, including forward references, and detect cycles."""

    def __init__(self, declarations: dict[str, object]) -> None:
        """Store declarations and initialize resolution state."""
        self.declarations = declarations
        self.values: dict[str, object] = {}
        self.active: set[str] = set()

    def resolve_all(self) -> dict[str, object]:
        """Evaluate every declaration and preserve its original order."""
        return {
            name: self.resolve(name)
            for name in self.declarations
        }

    def resolve(self, name: str) -> object:
        """Resolve one name, reporting unknown names and cyclic references."""
        if name in self.values:
            return self.values[name]
        if name in self.active:
            raise EvaluationError(f"Обнаружена циклическая ссылка: {name}.")
        if name not in self.declarations:
            raise EvaluationError(f"Неизвестная константа: {name}.")
        self.active.add(name)
        try:
            value = self.evaluate(self.declarations[name])
        finally:
            self.active.remove(name)
        self.values[name] = value
        return value

    def evaluate(self, value: object) -> object:
        """Recursively evaluate references, arrays, and operations."""
        if isinstance(value, Reference):
            return self.resolve(value.name)
        if isinstance(value, Operation):
            arguments = [self.evaluate(item) for item in value.arguments]
            return _apply_operation(value.name, arguments)
        if isinstance(value, list):
            return [self.evaluate(item) for item in value]
        return value


def translate_statements(
    statements: list[tuple[str, object]],
) -> dict[str, object]:
    """Evaluate declarations and return the resulting configuration mapping."""
    declarations: dict[str, object] = {}
    for name, value in statements:
        if name in declarations:
            raise EvaluationError(f"Константа {name} объявлена повторно.")
        declarations[name] = value
    return ConstantResolver(declarations).resolve_all()


def _apply_operation(name: str, arguments: list[object]) -> object:
    """Validate operands and dispatch a supported operation or function."""
    if name == "len()":
        _require_arity(name, arguments, UNARY_ARITY)
        if not isinstance(arguments[0], list):
            raise EvaluationError("Функция len() принимает массив.")
        return len(arguments[0])
    operation = BINARY_OPERATORS.get(name)
    if operation is None:
        raise EvaluationError(f"Неизвестная операция: {name}.")
    _require_arity(name, arguments, BINARY_ARITY)
    _require_numbers(name, arguments)
    return _run_operation(name, operation, arguments)


def _require_arity(
    name: str,
    arguments: list[object],
    expected: int,
) -> None:
    """Check that an operation receives its required number of operands."""
    if len(arguments) != expected:
        message = f"Операция {name} ожидает аргументов: {expected}."
        raise EvaluationError(message)


def _require_numbers(name: str, arguments: list[object]) -> None:
    """Reject non-numeric operands supplied to arithmetic operations."""
    valid = all(isinstance(item, (int, float)) for item in arguments)
    if not valid:
        raise EvaluationError(f"Операция {name} принимает только числа.")


def _run_operation(
    name: str,
    operation: Callable[[object, object], object],
    arguments: list[object],
) -> object:
    """Execute arithmetic and convert runtime failures to clear errors."""
    try:
        result = operation(arguments[0], arguments[1])
    except ZeroDivisionError as error:
        raise EvaluationError("Деление на ноль невозможно.") from error
    except (OverflowError, TypeError, ValueError) as error:
        message = f"Не удалось вычислить операцию {name}: {error}"
        raise EvaluationError(message) from error
    if isinstance(result, complex):
        raise EvaluationError("Комплексный результат не поддерживается.")
    return result