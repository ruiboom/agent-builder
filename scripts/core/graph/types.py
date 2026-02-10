"""Domain types for graph validation and compilation."""

from dataclasses import dataclass, field
from uuid import UUID

ENTRY = "entry"
EXIT = "exit"
ENTRY_EXIT = "entry_exit"


@dataclass
class ValidationError:
    """A single graph validation error."""

    error_type: str
    message: str
    node_ids: list[UUID] = field(default_factory=list)


@dataclass
class ValidationResult:
    """Result of validating a graph's structure."""

    is_valid: bool
    errors: list[ValidationError] = field(default_factory=list)


class GraphNotValidatedError(Exception):
    """Raised when compilation is attempted on an invalid graph."""

    pass
