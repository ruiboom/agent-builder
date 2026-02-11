import uuid

from sqlalchemy import select

from scripts.models.prompt import Prompt
from scripts.storage.repositories.base import BaseRepository


class PromptRepository(BaseRepository):
    """Repository for Prompt CRUD operations with active version filtering."""

    model = Prompt

    def list_active(self, agent_id: uuid.UUID, name: str) -> list[Prompt]:
        """Return active prompts for a given agent and name."""
        stmt = (
            select(Prompt)
            .where(Prompt.agent_id == agent_id)
            .where(Prompt.name == name)
            .where(Prompt.is_active.is_(True))
            .where(Prompt.deleted_at.is_(None))
        )
        return list(self.session.execute(stmt).scalars().all())

    def list_by_agent_id(self, agent_id: uuid.UUID) -> list[Prompt]:
        """Return all prompts for a given agent, ordered by name and version."""
        stmt = (
            select(Prompt)
            .where(Prompt.agent_id == agent_id)
            .where(Prompt.deleted_at.is_(None))
            .order_by(Prompt.name, Prompt.version)
        )
        return list(self.session.execute(stmt).scalars().all())

    def list_versions(self, agent_id: uuid.UUID, name: str) -> list[Prompt]:
        """Return all versions for agent+name, ordered by version."""
        stmt = (
            select(Prompt)
            .where(Prompt.agent_id == agent_id)
            .where(Prompt.name == name)
            .where(Prompt.deleted_at.is_(None))
            .order_by(Prompt.version)
        )
        return list(self.session.execute(stmt).scalars().all())
