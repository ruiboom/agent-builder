"""Tests for KnowledgeRepository — bulk_create_chunks method."""

from scripts.storage.repositories.knowledge import KnowledgeRepository


class TestKnowledgeRepositoryBulkCreate:
    """Tests for KnowledgeRepository.bulk_create_chunks method."""

    def test_bulk_create_chunks(self, db_session, create_document):
        """Test 8.14: DocumentChunkRepository — bulk create."""
        doc = create_document()
        repo = KnowledgeRepository(db_session)

        chunks_data = [
            {
                "document_id": doc.id,
                "content": f"chunk {i}",
                "embedding": None,
                "chunk_index": i,
            }
            for i in range(3)
        ]

        created = repo.bulk_create_chunks(chunks_data)
        assert len(created) == 3
