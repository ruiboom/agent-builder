class DuplicateEntityError(Exception):
    """Raised when an entity with a duplicate unique constraint is created."""

    pass


class ForeignKeyViolationError(Exception):
    """Raised when a foreign key constraint is violated."""

    pass


class EntityNotFoundError(Exception):
    """Raised when an entity is not found."""

    pass
