"""Typed errors with stable codes.

Every refusal the CLI can produce is one of these types. The ``code`` is
stable across releases so scripts can branch on it; the message is for
humans and may be reworded. Exit statuses follow one contract everywhere:
0 answered, 1 negative or partial answer, 2 unusable input/environment.
"""

from __future__ import annotations


class CalllineError(Exception):
    """Base class carrying a stable machine-readable code."""

    exit_status = 2

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message

    def as_dict(self) -> dict[str, str]:
        return {"error": self.code, "message": self.message}


class ValidationError(CalllineError):
    """Input that violates a field or domain rule."""


class NotFoundError(CalllineError):
    """A referenced record does not exist."""

    exit_status = 1


class ConflictError(CalllineError):
    """The write conflicts with existing state (uniqueness, lifecycle)."""

    exit_status = 1


class EnvironmentProblem(CalllineError):
    """The database, file, or environment cannot be used as asked."""


def validation(code: str, message: str) -> ValidationError:
    return ValidationError(code, message)


def not_found(what: str, key: object) -> NotFoundError:
    return NotFoundError("not_found", f"{what} {key!r} does not exist")


def conflict(code: str, message: str) -> ConflictError:
    return ConflictError(code, message)


def environment(code: str, message: str) -> EnvironmentProblem:
    return EnvironmentProblem(code, message)
