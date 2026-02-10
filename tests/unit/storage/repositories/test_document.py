"""Tests for DocumentRepository — CRUD operations on Document entities."""

import uuid

from scripts.storage.repositories.agent import AgentRepository
from scripts.storage.repositories.document import DocumentRepository
from scripts.storage.repositories.knowledge import KnowledgeRepository


class TestDocumentRepository:
    """Tests for DocumentRepository CRUD methods."""

    def test_creates_document_via_repository(self, db_session, create_knowledge_base):
        """Test 8.1: create persists a Document with correct fields."""
        kb = create_knowledge_base()
        doc_repo = DocumentRepository(db_session)

        doc = doc_repo.create(
            knowledge_base_id=kb.id,
            name="readme.md",
            source="/path/readme.md",
            status="pending",
        )

        assert doc.id is not None
        assert isinstance(doc.id, uuid.UUID)
        assert doc.knowledge_base_id == kb.id
        assert doc.name == "readme.md"
        assert doc.source == "/path/readme.md"
        assert doc.status == "pending"

    def test_fetches_document_by_id(self, db_session, create_knowledge_base):
        """Test 8.2: get_by_id returns the Document with matching fields."""
        kb = create_knowledge_base()
        doc_repo = DocumentRepository(db_session)

        created = doc_repo.create(
            knowledge_base_id=kb.id,
            name="design.md",
            source="/path/design.md",
            status="pending",
        )

        fetched = doc_repo.get_by_id(created.id)

        assert fetched is not None
        assert fetched.id == created.id
        assert fetched.name == "design.md"

    def test_updates_document_status(self, db_session, create_knowledge_base):
        """Test 8.3: update changes the status field."""
        kb = create_knowledge_base()
        doc_repo = DocumentRepository(db_session)

        doc = doc_repo.create(
            knowledge_base_id=kb.id,
            name="notes.md",
            source="/path/notes.md",
            status="pending",
        )

        updated = doc_repo.update(doc.id, status="processing")

        assert updated.status == "processing"

    def test_returns_none_for_missing_document(self, db_session):
        """Test 8.4: get_by_id returns None for a non-existent document ID."""
        doc_repo = DocumentRepository(db_session)

        result = doc_repo.get_by_id(uuid.uuid4())

        assert result is None
