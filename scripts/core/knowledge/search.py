"""Vector similarity search using pgvector cosine distance."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from scripts.models.knowledge import Document, DocumentChunk


class VectorSearch:
    """Queries pgvector for similar document chunks by cosine distance."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def search(
        self,
        query_embedding: list[float],
        knowledge_base_id: UUID,
        limit: int = 10,
    ) -> list[DocumentChunk]:
        """Search for document chunks by cosine similarity."""
        stmt = (
            select(DocumentChunk)
            .join(Document, DocumentChunk.document_id == Document.id)
            .where(Document.knowledge_base_id == knowledge_base_id)
            .where(DocumentChunk.embedding.is_not(None))
            .order_by(DocumentChunk.embedding.cosine_distance(query_embedding))
            .limit(limit)
        )
        return list(self._session.execute(stmt).scalars().all())
