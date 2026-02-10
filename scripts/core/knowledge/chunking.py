"""Text chunking configuration and splitter for document ingestion."""

from dataclasses import dataclass


@dataclass
class ChunkingConfig:
    """Configuration for text chunking — chunk_size and chunk_overlap."""

    chunk_size: int
    chunk_overlap: int

    def __post_init__(self) -> None:
        pass


def split_text(text: str, config: ChunkingConfig) -> list[str]:
    """Split text into chunks according to the chunking configuration."""
    raise NotImplementedError
