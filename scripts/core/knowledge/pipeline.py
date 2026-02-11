"""Knowledge pipeline — document ingestion with chunking and embedding."""

import logging
from pathlib import Path
from uuid import UUID

from scripts.core.knowledge.chunking import ChunkingConfig, split_text
from scripts.core.knowledge.embedding import EmbeddingProvider
from scripts.storage.exceptions import EntityNotFoundError
from scripts.storage.repositories.document import DocumentRepository
from scripts.storage.repositories.knowledge import KnowledgeRepository

logger = logging.getLogger(__name__)


class KnowledgePipeline:
    """Ingests documents: reads content, chunks, embeds, stores."""

    def __init__(
        self,
        document_repo: DocumentRepository,
        knowledge_repo: KnowledgeRepository,
        embedding_provider: EmbeddingProvider,
        config: ChunkingConfig,
    ) -> None:
        self._document_repo = document_repo
        self._knowledge_repo = knowledge_repo
        self._embedding_provider = embedding_provider
        self._config = config

    def ingest(self, document_id: UUID) -> None:
        """Ingest a document — read, chunk, embed, and store."""
        document = self._document_repo.get_by_id(document_id)
        if document is None:
            raise EntityNotFoundError(f"Document not found: {document_id}")

        logger.info("Ingesting document %s", document_id)
        self._document_repo.update(document_id, status="processing")

        try:
            content = Path(document.source).read_text()  # type: ignore[attr-defined]

            if not content:
                self._document_repo.update(document_id, status="failed")
                raise ValueError("Document content is empty")

            chunk_texts = split_text(content, self._config)
            logger.info("Document %s: %d chunks", document_id, len(chunk_texts))
            embeddings = self._embedding_provider.embed(chunk_texts)

            chunks = [
                {
                    "document_id": document_id,
                    "content": text,
                    "embedding": embedding,
                    "chunk_index": idx,
                }
                for idx, (text, embedding) in enumerate(zip(chunk_texts, embeddings))
            ]

            self._knowledge_repo.bulk_create_chunks(chunks)
            self._document_repo.update(document_id, status="ready")
            logger.info("Document %s ingested successfully", document_id)

        except Exception:
            logger.error("Document %s ingestion failed", document_id, exc_info=True)
            self._document_repo.update(document_id, status="failed")
            raise
