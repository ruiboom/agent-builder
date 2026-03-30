"""Repository for Document CRUD operations."""

import uuid

from sqlalchemy import select

from scripts.models.knowledge import Document
from scripts.storage.repositories.base import BaseRepository


class DocumentRepository(BaseRepository):
    """Repository for Document entities — extends BaseRepository."""

    model = Document

    def list_by_knowledge_base_id(self, knowledge_base_id: uuid.UUID) -> list[Document]:
        """Return all documents for a given knowledge base."""
        stmt = (
            select(Document)
            .where(Document.knowledge_base_id == knowledge_base_id)
            .where(Document.deleted_at.is_(None))
            .order_by(Document.created_at)
        )
        return list(self.session.execute(stmt).scalars().all())
