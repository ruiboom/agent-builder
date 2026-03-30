import uuid

from sqlalchemy import select

from scripts.models.python_function import PythonFunction
from scripts.storage.repositories.base import BaseRepository


class PythonFunctionRepository(BaseRepository):
    """Repository for PythonFunction CRUD with active version filtering."""

    model = PythonFunction

    def list_active(self, agent_id: uuid.UUID, name: str) -> list[PythonFunction]:
        """Return active functions for a given agent and name."""
        stmt = (
            select(PythonFunction)
            .where(PythonFunction.agent_id == agent_id)
            .where(PythonFunction.name == name)
            .where(PythonFunction.is_active.is_(True))
            .where(PythonFunction.deleted_at.is_(None))
        )
        return list(self.session.execute(stmt).scalars().all())

    def list_by_agent_id(self, agent_id: uuid.UUID) -> list[PythonFunction]:
        """Return all functions for a given agent, ordered by name and version."""
        stmt = (
            select(PythonFunction)
            .where(PythonFunction.agent_id == agent_id)
            .where(PythonFunction.deleted_at.is_(None))
            .order_by(PythonFunction.name, PythonFunction.version)
        )
        return list(self.session.execute(stmt).scalars().all())

    def list_versions(self, agent_id: uuid.UUID, name: str) -> list[PythonFunction]:
        """Return all versions for agent+name, ordered by version."""
        stmt = (
            select(PythonFunction)
            .where(PythonFunction.agent_id == agent_id)
            .where(PythonFunction.name == name)
            .where(PythonFunction.deleted_at.is_(None))
            .order_by(PythonFunction.version)
        )
        return list(self.session.execute(stmt).scalars().all())
