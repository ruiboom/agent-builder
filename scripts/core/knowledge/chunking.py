"""Text chunking configuration and splitter for document ingestion."""

from dataclasses import dataclass


@dataclass
class ChunkingConfig:
    """Configuration for text chunking — chunk_size and chunk_overlap."""

    chunk_size: int
    chunk_overlap: int

    def __post_init__(self) -> None:
        if self.chunk_size <= 0:
            raise ValueError("chunk_size must be greater than 0")
        if self.chunk_overlap >= self.chunk_size:
            raise ValueError("chunk_overlap must be less than chunk_size")


def split_text(text: str, config: ChunkingConfig) -> list[str]:
    """Split text into chunks according to the chunking configuration."""
    chunks: list[str] = []
    step = config.chunk_size - config.chunk_overlap
    start = 0
    while start < len(text):
        end = min(start + config.chunk_size, len(text))
        chunks.append(text[start:end])
        if end >= len(text):
            break
        start += step
    return chunks
