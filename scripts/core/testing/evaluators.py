"""Evaluator implementations — exact match, contains, and semantic similarity."""

import math

from scripts.core.knowledge.embedding import EmbeddingProvider


class ExactMatchEvaluator:
    """Returns 1.0 if actual equals expected, 0.0 otherwise."""

    name: str = "exact_match"

    def score(self, expected: str, actual: str) -> float:
        """Score by exact string equality."""
        return 1.0 if expected == actual else 0.0


class ContainsEvaluator:
    """Returns 1.0 if expected substring is found in actual, 0.0 otherwise."""

    name: str = "contains"

    def score(self, expected: str, actual: str) -> float:
        """Score by substring containment."""
        return 1.0 if expected in actual else 0.0


class SemanticSimilarityEvaluator:
    """Returns cosine similarity between embeddings of expected and actual."""

    name: str = "semantic_similarity"

    def __init__(self, embedding_provider: EmbeddingProvider) -> None:
        self._embedding_provider = embedding_provider

    def score(self, expected: str, actual: str) -> float:
        """Score by semantic similarity using embeddings."""
        try:
            vectors = self._embedding_provider.embed([expected, actual])
            vec_a = vectors[0]
            vec_b = vectors[1]
            return self._cosine_similarity(vec_a, vec_b)
        except Exception:
            return 0.0

    @staticmethod
    def _cosine_similarity(a: list[float], b: list[float]) -> float:
        """Compute cosine similarity between two vectors, clamped to [0.0, 1.0]."""
        dot_product = sum(x * y for x, y in zip(a, b))
        norm_a = math.sqrt(sum(x * x for x in a))
        norm_b = math.sqrt(sum(x * x for x in b))

        if norm_a == 0.0 or norm_b == 0.0:
            return 0.0

        similarity = dot_product / (norm_a * norm_b)
        return max(0.0, min(1.0, similarity))
