"""Integration tests for VectorSearch — cosine similarity queries with real PostgreSQL."""

import uuid

from scripts.core.knowledge.search import VectorSearch
from scripts.models.knowledge import Document, DocumentChunk, KnowledgeBase


class TestVectorSearch:
    """Tests for VectorSearch.search with real pgvector queries."""

    def test_returns_chunks_ranked_by_cosine_similarity(
        self, db_session, create_agent, create_knowledge_base, create_document
    ):
        """Test 5.1: Chunks returned in order of cosine similarity to query vector."""
        kb = create_knowledge_base()
        doc = create_document(knowledge_base_id=kb.id)

        # Create 3 chunks with distinct embeddings
        # Query vector will be closest to chunk 2
        chunk1 = DocumentChunk(
            document_id=doc.id,
            content="chunk one",
            embedding=[1.0] + [0.0] * 767,
            chunk_index=0,
        )
        chunk2 = DocumentChunk(
            document_id=doc.id,
            content="chunk two",
            embedding=[0.0, 1.0] + [0.0] * 766,
            chunk_index=1,
        )
        chunk3 = DocumentChunk(
            document_id=doc.id,
            content="chunk three",
            embedding=[0.0, 0.0, 1.0] + [0.0] * 765,
            chunk_index=2,
        )
        db_session.add_all([chunk1, chunk2, chunk3])
        db_session.flush()

        search = VectorSearch(db_session)
        # Query closest to chunk2's embedding
        query = [0.0, 1.0] + [0.0] * 766

        results = search.search(query, kb.id, limit=10)

        assert len(results) == 3
        assert results[0].content == "chunk two"

    def test_scopes_results_to_specific_knowledge_base(
        self, db_session, create_agent, create_knowledge_base, create_document
    ):
        """Test 5.2: Search returns chunks from specified knowledge base only."""
        agent = create_agent()
        kb_a = create_knowledge_base(agent_id=agent.id, name="kb-a")
        kb_b = create_knowledge_base(agent_id=agent.id, name="kb-b")
        doc_a = create_document(knowledge_base_id=kb_a.id, name="doc-a.md")
        doc_b = create_document(knowledge_base_id=kb_b.id, name="doc-b.md")

        chunk_a = DocumentChunk(
            document_id=doc_a.id,
            content="from kb-a",
            embedding=[1.0] + [0.0] * 767,
            chunk_index=0,
        )
        chunk_b = DocumentChunk(
            document_id=doc_b.id,
            content="from kb-b",
            embedding=[1.0] + [0.0] * 767,
            chunk_index=0,
        )
        db_session.add_all([chunk_a, chunk_b])
        db_session.flush()

        search = VectorSearch(db_session)
        query = [1.0] + [0.0] * 767

        results = search.search(query, kb_a.id)

        assert len(results) == 1
        assert results[0].content == "from kb-a"

    def test_respects_limit_parameter(
        self, db_session, create_knowledge_base, create_document
    ):
        """Test 5.3: Search returns at most limit results."""
        kb = create_knowledge_base()
        doc = create_document(knowledge_base_id=kb.id)

        for i in range(10):
            embedding = [0.0] * 768
            embedding[i % 768] = 1.0
            chunk = DocumentChunk(
                document_id=doc.id,
                content=f"chunk-{i}",
                embedding=embedding,
                chunk_index=i,
            )
            db_session.add(chunk)
        db_session.flush()

        search = VectorSearch(db_session)
        query = [1.0] + [0.0] * 767

        results = search.search(query, kb.id, limit=3)

        assert len(results) == 3

    def test_returns_empty_list_when_no_chunks_have_embeddings(
        self, db_session, create_knowledge_base, create_document
    ):
        """Test 5.4: Search returns empty list when all chunks have null embeddings."""
        kb = create_knowledge_base()
        doc = create_document(knowledge_base_id=kb.id)

        chunk = DocumentChunk(
            document_id=doc.id,
            content="no embedding",
            embedding=None,
            chunk_index=0,
        )
        db_session.add(chunk)
        db_session.flush()

        search = VectorSearch(db_session)
        query = [1.0] + [0.0] * 767

        results = search.search(query, kb.id)

        assert results == []

    def test_returns_empty_list_for_empty_knowledge_base(
        self, db_session, create_knowledge_base
    ):
        """Test 5.5: Search returns empty list when knowledge base has no documents."""
        kb = create_knowledge_base()

        search = VectorSearch(db_session)
        query = [1.0] + [0.0] * 767

        results = search.search(query, kb.id)

        assert results == []
