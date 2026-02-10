"""Tests for KnowledgeBase, Document, and DocumentChunk models."""

import uuid

import pytest
from scripts.models.knowledge import Document, DocumentChunk, KnowledgeBase
from sqlalchemy.exc import IntegrityError


class TestKnowledgeBaseModel:
    """Tests for KnowledgeBase entity creation."""

    def test_create_knowledge_base_with_required_fields(self, db_session, create_agent):
        """Test 5.1: Create KnowledgeBase with required fields."""
        agent = create_agent()
        kb = KnowledgeBase(agent_id=agent.id, name="docs")
        db_session.add(kb)
        db_session.flush()

        assert kb.id is not None
        assert isinstance(kb.id, uuid.UUID)


class TestDocumentModel:
    """Tests for Document entity creation and constraints."""

    def test_create_document_with_required_fields(
        self, db_session, create_knowledge_base
    ):
        """Test 5.2: Create Document with required fields."""
        kb = create_knowledge_base()
        doc = Document(
            knowledge_base_id=kb.id,
            name="readme.md",
            source="/path/readme.md",
            status="pending",
        )
        db_session.add(doc)
        db_session.flush()

        assert doc.id is not None
        assert isinstance(doc.id, uuid.UUID)

    def test_document_requires_valid_knowledge_base_id(self, db_session):
        """Test 5.7: Document requires valid knowledge_base_id."""
        doc = Document(
            knowledge_base_id=uuid.uuid4(),
            name="orphan.md",
            source="/path/orphan.md",
            status="pending",
        )
        db_session.add(doc)

        with pytest.raises(IntegrityError):
            db_session.flush()


class TestDocumentChunkModel:
    """Tests for DocumentChunk entity creation."""

    def test_create_document_chunk_with_embedding(self, db_session, create_document):
        """Test 5.3: Create DocumentChunk with embedding."""
        doc = create_document()
        embedding = [0.1] * 768
        chunk = DocumentChunk(
            document_id=doc.id,
            content="chunk text",
            embedding=embedding,
            chunk_index=0,
        )
        db_session.add(chunk)
        db_session.flush()
        db_session.expire(chunk)

        assert chunk.id is not None
        assert len(chunk.embedding) == 768

    def test_document_chunk_with_null_embedding(self, db_session, create_document):
        """Test 5.4: DocumentChunk with null embedding."""
        doc = create_document()
        chunk = DocumentChunk(
            document_id=doc.id,
            content="chunk text",
            embedding=None,
            chunk_index=0,
        )
        db_session.add(chunk)
        db_session.flush()

        assert chunk.embedding is None


class TestKnowledgeRelationships:
    """Tests for knowledge model relationships."""

    def test_knowledge_base_document_one_to_many(
        self, db_session, create_knowledge_base
    ):
        """Test 5.5: KnowledgeBase-Document one-to-many relationship."""
        kb = create_knowledge_base()
        doc1 = Document(
            knowledge_base_id=kb.id,
            name="doc1.md",
            source="/path/doc1.md",
            status="pending",
        )
        doc2 = Document(
            knowledge_base_id=kb.id,
            name="doc2.md",
            source="/path/doc2.md",
            status="pending",
        )
        db_session.add_all([doc1, doc2])
        db_session.flush()
        db_session.expire_all()

        assert len(kb.documents) == 2

    def test_document_chunk_one_to_many_ordered(self, db_session, create_document):
        """Test 5.6: Document-DocumentChunk one-to-many ordered by chunk_index."""
        doc = create_document()
        chunk2 = DocumentChunk(
            document_id=doc.id, content="second", embedding=None, chunk_index=2
        )
        chunk0 = DocumentChunk(
            document_id=doc.id, content="first", embedding=None, chunk_index=0
        )
        chunk1 = DocumentChunk(
            document_id=doc.id, content="middle", embedding=None, chunk_index=1
        )
        db_session.add_all([chunk2, chunk0, chunk1])
        db_session.flush()
        db_session.expire_all()

        chunks = doc.chunks
        assert len(chunks) == 3
        assert chunks[0].chunk_index == 0
        assert chunks[1].chunk_index == 1
        assert chunks[2].chunk_index == 2
