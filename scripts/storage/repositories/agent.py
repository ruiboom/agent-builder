from scripts.models.agent import Agent
from scripts.storage.repositories.base import BaseRepository


class AgentRepository(BaseRepository):
    """Repository for Agent CRUD operations."""

    model = Agent
