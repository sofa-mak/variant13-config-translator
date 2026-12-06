"""Immutable syntax nodes used for constant references and operations."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Reference:
    """Reference to a constant declared in the source file."""

    name: str


@dataclass(frozen=True)
class Operation:
    """Operation name and its unevaluated prefix arguments."""

    name: str
    arguments: tuple[object, ...]
