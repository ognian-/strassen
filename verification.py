"""Optimization-safe helpers shared by audit verifiers.

Correctness checks in this project must not depend on ``assert`` because
``python -O`` removes assertions.  Test-only assertions may still be useful to
developers, but they cannot support a claim registered as ``comp``.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, TypeVar


class VerificationError(RuntimeError):
    """A claimed exact verification condition failed."""


def require(condition: bool, message: str) -> None:
    """Raise in normal and optimized Python when *condition* is false."""
    if not condition:
        raise VerificationError(message)


T = TypeVar("T", bound=BaseException)


def require_rejected(action: Callable[[], object], *, label: str,
                     error: type[T] = VerificationError) -> None:
    """Require a negative/mutation fixture to fail with the declared error."""
    try:
        action()
    except error:
        return
    raise VerificationError(f"negative fixture was accepted: {label}")


@dataclass(frozen=True)
class CheckResult:
    name: str
    passed: bool
    detail: str = ""

