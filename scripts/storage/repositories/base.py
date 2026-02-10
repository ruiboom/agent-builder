import uuid
from typing import Any

from sqlalchemy.orm import Session

from scripts.models.base import Base


class BaseRepository:
    """Base repository with shared CRUD methods."""

    model: type[Base]

    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, **kwargs: Any) -> Base:
        """Create and persist an entity."""
        raise NotImplementedError

    def get_by_id(self, id: uuid.UUID, include_deleted: bool = False) -> Base | None:
        """Fetch an entity by primary key."""
        raise NotImplementedError

    def list(
        self,
        limit: int | None = None,
        offset: int | None = None,
        include_deleted: bool = False,
    ) -> list[Base]:
        """Fetch all entities with optional pagination."""
        raise NotImplementedError

    def update(self, id: uuid.UUID, **kwargs: Any) -> Base:
        """Modify fields on an existing entity."""
        raise NotImplementedError

    def soft_delete(self, id: uuid.UUID) -> Base:
        """Set deleted_at to now (idempotent)."""
        raise NotImplementedError
