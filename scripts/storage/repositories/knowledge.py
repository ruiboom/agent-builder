from typing import Any

from scripts.models.knowledge import DocumentChunk, KnowledgeBase
from scripts.storage.repositories.base import BaseRepository


class KnowledgeRepository(BaseRepository):
    """Repository for KnowledgeBase, Document, and DocumentChunk CRUD operations."""

    model = KnowledgeBase

    def bulk_create_chunks(self, chunks: list[dict[str, Any]]) -> list[DocumentChunk]:
        """Bulk create DocumentChunks."""
        entities = [DocumentChunk(**data) for data in chunks]
        self.session.add_all(entities)
        self.session.flush()
        return entities
