"""Base classes and mixins shared by all domain models."""

from datetime import UTC, datetime

from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def _utc_now() -> datetime:
    """Return the current UTC datetime for use as an onupdate default."""
    return datetime.now(UTC)


class Base(DeclarativeBase):
    """SQLAlchemy declarative base for all domain entities."""


class TimestampMixin:
    """Mixin that adds ``created_at`` and ``updated_at`` timestamp columns.

    ``created_at`` is set once on insert via a server default.
    ``updated_at`` is set on insert and refreshed on every flush.
    """

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=_utc_now,
        nullable=False,
    )


class SoftDeleteMixin:
    """Mixin that adds a ``deleted_at`` column for soft-delete support.

    When ``deleted_at`` is ``None`` the record is active. Setting it to a
    datetime marks the record as soft-deleted.
    """

    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        default=None,
    )
