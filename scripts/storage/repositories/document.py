"""Repository for Document CRUD operations."""

from scripts.models.knowledge import Document
from scripts.storage.repositories.base import BaseRepository


class DocumentRepository(BaseRepository):
    """Repository for Document entities — extends BaseRepository."""

    model = Document
