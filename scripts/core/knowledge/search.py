"""Vector similarity search using pgvector cosine distance."""

from uuid import UUID

from sqlalchemy.orm import Session

from scripts.models.knowledge import DocumentChunk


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
        raise NotImplementedError
