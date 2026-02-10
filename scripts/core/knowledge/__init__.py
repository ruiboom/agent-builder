"""Knowledge module — document ingestion, embedding, and vector search."""

from scripts.core.knowledge.chunking import ChunkingConfig, split_text
from scripts.core.knowledge.embedding import (
    EmbeddingProvider,
    SentenceTransformerProvider,
)
from scripts.core.knowledge.pipeline import KnowledgePipeline
from scripts.core.knowledge.search import VectorSearch

__all__ = [
    "ChunkingConfig",
    "split_text",
    "EmbeddingProvider",
    "SentenceTransformerProvider",
    "KnowledgePipeline",
    "VectorSearch",
]
