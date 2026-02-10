"""Tests for KnowledgePipeline — document ingestion with chunking and embedding."""

import uuid
from pathlib import Path
from typing import Any

import pytest

from scripts.core.knowledge.chunking import ChunkingConfig
from scripts.core.knowledge.pipeline import KnowledgePipeline
from scripts.models.knowledge import Document
from scripts.storage.exceptions import EntityNotFoundError


class StubDocument:
    """Minimal Document-like object for testing."""

    def __init__(
        self, id: uuid.UUID, source: str, status: str = "pending"
    ) -> None:
        self.id = id
        self.source = source
        self.status = status


class StubDocumentRepository:
    """Stub document repository that tracks calls."""

    def __init__(self, document: StubDocument | None = None) -> None:
        self._document = document
        self.update_calls: list[dict[str, Any]] = []

    def get_by_id(
        self, id: uuid.UUID, include_deleted: bool = False
    ) -> StubDocument | None:
        return self._document

    def update(self, id: uuid.UUID, **kwargs: Any) -> StubDocument:
        self.update_calls.append({"id": id, **kwargs})
        if self._document is not None:
            for key, value in kwargs.items():
                setattr(self._document, key, value)
            return self._document
        raise EntityNotFoundError(f"Document not found: {id}")


class StubKnowledgeRepository:
    """Stub knowledge repository that records bulk_create_chunks calls."""

    def __init__(self) -> None:
        self.created_chunks: list[dict[str, Any]] = []

    def bulk_create_chunks(self, chunks: list[dict[str, Any]]) -> list[Any]:
        self.created_chunks = chunks
        return chunks


class StubEmbeddingProvider:
    """Deterministic embedding provider that returns fixed 768-dim vectors."""

    def embed(self, texts: list[str]) -> list[list[float]]:
        return [[0.1] * 768 for _ in texts]


class FailingEmbeddingProvider:
    """Embedding provider that raises RuntimeError."""

    def embed(self, texts: list[str]) -> list[list[float]]:
        raise RuntimeError("Embedding provider failed")


class TestKnowledgePipeline:
    """Tests for KnowledgePipeline.ingest method."""

    def test_ingests_document_creates_chunks_with_embeddings(self, tmp_path):
        """Test 3.1: Pipeline creates 3 DocumentChunk rows with 768-dim embeddings."""
        doc_id = uuid.uuid4()
        filepath = tmp_path / "doc.txt"
        filepath.write_text("a" * 500)

        doc = StubDocument(id=doc_id, source=str(filepath))
        doc_repo = StubDocumentRepository(doc)
        kb_repo = StubKnowledgeRepository()
        provider = StubEmbeddingProvider()
        config = ChunkingConfig(chunk_size=200, chunk_overlap=50)

        pipeline = KnowledgePipeline(doc_repo, kb_repo, provider, config)  # type: ignore[arg-type]
        pipeline.ingest(doc_id)

        assert len(kb_repo.created_chunks) == 3
        for chunk in kb_repo.created_chunks:
            assert chunk["embedding"] is not None
            assert len(chunk["embedding"]) == 768

    def test_sets_status_processing_then_ready_on_success(self, tmp_path):
        """Test 3.2: Pipeline transitions status pending → processing → ready."""
        doc_id = uuid.uuid4()
        filepath = tmp_path / "doc.txt"
        filepath.write_text("content here")

        doc = StubDocument(id=doc_id, source=str(filepath))
        doc_repo = StubDocumentRepository(doc)
        kb_repo = StubKnowledgeRepository()
        provider = StubEmbeddingProvider()
        config = ChunkingConfig(chunk_size=200, chunk_overlap=0)

        pipeline = KnowledgePipeline(doc_repo, kb_repo, provider, config)  # type: ignore[arg-type]
        pipeline.ingest(doc_id)

        statuses = [call.get("status") for call in doc_repo.update_calls if "status" in call]
        assert "processing" in statuses
        assert "ready" in statuses
        # processing should come before ready
        assert statuses.index("processing") < statuses.index("ready")

    def test_sets_status_failed_on_embedding_provider_error(self, tmp_path):
        """Test 3.3: Pipeline sets status to failed and re-raises on provider error."""
        doc_id = uuid.uuid4()
        filepath = tmp_path / "doc.txt"
        filepath.write_text("some content for embedding")

        doc = StubDocument(id=doc_id, source=str(filepath))
        doc_repo = StubDocumentRepository(doc)
        kb_repo = StubKnowledgeRepository()
        provider = FailingEmbeddingProvider()
        config = ChunkingConfig(chunk_size=200, chunk_overlap=0)

        pipeline = KnowledgePipeline(doc_repo, kb_repo, provider, config)  # type: ignore[arg-type]

        with pytest.raises(RuntimeError, match="Embedding provider failed"):
            pipeline.ingest(doc_id)

        assert doc.status == "failed"

    def test_rejects_document_with_empty_file_content(self, tmp_path):
        """Test 3.4: Pipeline sets status to failed and raises error for empty content."""
        doc_id = uuid.uuid4()
        filepath = tmp_path / "empty.txt"
        filepath.write_text("")

        doc = StubDocument(id=doc_id, source=str(filepath))
        doc_repo = StubDocumentRepository(doc)
        kb_repo = StubKnowledgeRepository()
        provider = StubEmbeddingProvider()
        config = ChunkingConfig(chunk_size=200, chunk_overlap=0)

        pipeline = KnowledgePipeline(doc_repo, kb_repo, provider, config)  # type: ignore[arg-type]

        with pytest.raises(Exception):
            pipeline.ingest(doc_id)

        assert doc.status == "failed"

    def test_creates_single_chunk_for_small_content(self, tmp_path):
        """Test 3.5: Content shorter than chunk_size produces 1 DocumentChunk."""
        doc_id = uuid.uuid4()
        filepath = tmp_path / "small.txt"
        filepath.write_text("x" * 100)

        doc = StubDocument(id=doc_id, source=str(filepath))
        doc_repo = StubDocumentRepository(doc)
        kb_repo = StubKnowledgeRepository()
        provider = StubEmbeddingProvider()
        config = ChunkingConfig(chunk_size=200, chunk_overlap=0)

        pipeline = KnowledgePipeline(doc_repo, kb_repo, provider, config)  # type: ignore[arg-type]
        pipeline.ingest(doc_id)

        assert len(kb_repo.created_chunks) == 1

    def test_raises_entity_not_found_for_nonexistent_document(self):
        """Test 3.6: Pipeline raises EntityNotFoundError for missing document."""
        doc_repo = StubDocumentRepository(None)
        kb_repo = StubKnowledgeRepository()
        provider = StubEmbeddingProvider()
        config = ChunkingConfig(chunk_size=200, chunk_overlap=0)

        pipeline = KnowledgePipeline(doc_repo, kb_repo, provider, config)  # type: ignore[arg-type]

        with pytest.raises(EntityNotFoundError):
            pipeline.ingest(uuid.uuid4())

    def test_chunks_have_correct_chunk_index_values(self, tmp_path):
        """Test 3.7: Chunks have sequential 0-based chunk_index values."""
        doc_id = uuid.uuid4()
        filepath = tmp_path / "doc.txt"
        filepath.write_text("a" * 500)

        doc = StubDocument(id=doc_id, source=str(filepath))
        doc_repo = StubDocumentRepository(doc)
        kb_repo = StubKnowledgeRepository()
        provider = StubEmbeddingProvider()
        config = ChunkingConfig(chunk_size=200, chunk_overlap=50)

        pipeline = KnowledgePipeline(doc_repo, kb_repo, provider, config)  # type: ignore[arg-type]
        pipeline.ingest(doc_id)

        indices = [chunk["chunk_index"] for chunk in kb_repo.created_chunks]
        assert indices == [0, 1, 2]

    def test_chunks_overlap_correctly(self, tmp_path):
        """Test 3.8: Second chunk starts at chunk_size - overlap characters into text."""
        doc_id = uuid.uuid4()
        filepath = tmp_path / "doc.txt"
        text = "".join(str(i % 10) for i in range(500))
        filepath.write_text(text)

        doc = StubDocument(id=doc_id, source=str(filepath))
        doc_repo = StubDocumentRepository(doc)
        kb_repo = StubKnowledgeRepository()
        provider = StubEmbeddingProvider()
        config = ChunkingConfig(chunk_size=200, chunk_overlap=50)

        pipeline = KnowledgePipeline(doc_repo, kb_repo, provider, config)  # type: ignore[arg-type]
        pipeline.ingest(doc_id)

        # Second chunk content should start at position 150 in original text
        second_chunk_content = kb_repo.created_chunks[1]["content"]
        assert second_chunk_content[:50] == text[150:200]
