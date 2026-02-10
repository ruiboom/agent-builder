"""Embedding provider protocol and implementations."""

from typing import Protocol, runtime_checkable


@runtime_checkable
class EmbeddingProvider(Protocol):
    """Protocol for embedding text into vectors."""

    def embed(self, texts: list[str]) -> list[list[float]]: ...


class SentenceTransformerProvider:
    """Embedding provider using sentence-transformers."""

    def __init__(self, model_name: str = "all-mpnet-base-v2") -> None:
        self._model_name = model_name

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Embed a list of texts into vectors."""
        raise NotImplementedError
