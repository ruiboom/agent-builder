import uuid
from typing import Any

from sqlalchemy import select

from scripts.models.knowledge import DocumentChunk, KnowledgeBase
from scripts.storage.repositories.base import BaseRepository


class KnowledgeRepository(BaseRepository):
    """Repository for KnowledgeBase, Document, and DocumentChunk CRUD operations."""

    model = KnowledgeBase

    def list_by_agent_id(self, agent_id: uuid.UUID) -> list[KnowledgeBase]:
        """Return all knowledge bases for a given agent."""
        stmt = (
            select(KnowledgeBase)
            .where(KnowledgeBase.agent_id == agent_id)
            .where(KnowledgeBase.deleted_at.is_(None))
            .order_by(KnowledgeBase.created_at)
        )
        return list(self.session.execute(stmt).scalars().all())

    def bulk_create_chunks(self, chunks: list[dict[str, Any]]) -> list[DocumentChunk]:
        """Bulk create DocumentChunks."""
        entities = [DocumentChunk(**data) for data in chunks]
        self.session.add_all(entities)
        self.session.flush()
        return entities
