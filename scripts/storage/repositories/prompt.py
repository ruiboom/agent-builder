import uuid

from scripts.models.prompt import Prompt
from scripts.storage.repositories.base import BaseRepository


class PromptRepository(BaseRepository):
    """Repository for Prompt CRUD operations with active version filtering."""

    model = Prompt

    def list_active(self, agent_id: uuid.UUID, name: str) -> list[Prompt]:
        """Return active prompts for a given agent and name."""
        raise NotImplementedError
