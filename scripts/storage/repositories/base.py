import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from scripts.models.base import Base
from scripts.storage.exceptions import DuplicateEntityError, EntityNotFoundError


class BaseRepository:
    """Base repository with shared CRUD methods."""

    model: type[Base]

    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, **kwargs: Any) -> Base:
        """Create and persist an entity."""
        entity = self.model(**kwargs)
        self.session.add(entity)
        try:
            self.session.flush()
        except IntegrityError as exc:
            self.session.rollback()
            error_msg = str(exc.orig).lower()
            if "unique" in error_msg or "duplicate" in error_msg:
                raise DuplicateEntityError(
                    f"Duplicate {self.model.__name__}: {exc.orig}"
                ) from exc
            raise
        return entity

    def get_by_id(self, id: uuid.UUID, include_deleted: bool = False) -> Base | None:
        """Fetch an entity by primary key."""
        stmt = select(self.model).where(self.model.id == id)  # type: ignore[attr-defined]
        if not include_deleted:
            stmt = stmt.where(self.model.deleted_at.is_(None))  # type: ignore[attr-defined]
        return self.session.execute(stmt).scalar_one_or_none()

    def list(
        self,
        limit: int | None = None,
        offset: int | None = None,
        include_deleted: bool = False,
    ) -> list[Base]:
        """Fetch all entities with optional pagination."""
        stmt = select(self.model)
        if not include_deleted:
            stmt = stmt.where(self.model.deleted_at.is_(None))  # type: ignore[attr-defined]
        if offset is not None:
            stmt = stmt.offset(offset)
        if limit is not None:
            stmt = stmt.limit(limit)
        return list(self.session.execute(stmt).scalars().all())

    def update(self, id: uuid.UUID, **kwargs: Any) -> Base:
        """Modify fields on an existing entity."""
        entity = self.get_by_id(id)
        if entity is None:
            raise EntityNotFoundError(f"{self.model.__name__} not found: {id}")
        for key, value in kwargs.items():
            setattr(entity, key, value)
        self.session.flush()
        return entity

    def soft_delete(self, id: uuid.UUID) -> Base:
        """Set deleted_at to now (idempotent)."""
        entity = self.get_by_id(id, include_deleted=True)
        if entity is None:
            raise EntityNotFoundError(f"{self.model.__name__} not found: {id}")
        if entity.deleted_at is None:  # type: ignore[attr-defined]
            entity.deleted_at = datetime.now(UTC)  # type: ignore[attr-defined]
            self.session.flush()
        return entity
