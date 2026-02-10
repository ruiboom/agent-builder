"""Knowledge pipeline — document ingestion with chunking and embedding."""

from uuid import UUID

from scripts.core.knowledge.chunking import ChunkingConfig
from scripts.core.knowledge.embedding import EmbeddingProvider
from scripts.storage.repositories.document import DocumentRepository
from scripts.storage.repositories.knowledge import KnowledgeRepository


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
        raise NotImplementedError
