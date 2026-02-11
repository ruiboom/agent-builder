"""Unit tests for evaluator implementations (Tests 2.1-2.10)."""

from scripts.core.testing.evaluators import (
    ContainsEvaluator,
    ExactMatchEvaluator,
    SemanticSimilarityEvaluator,
)

# --- Stub EmbeddingProvider ---


class StubEmbeddingProvider:
    """Returns pre-configured vectors for testing."""

    def __init__(
        self,
        vectors: list[list[float]] | None = None,
        raise_error: Exception | None = None,
    ) -> None:
        self._vectors = vectors or []
        self._raise_error = raise_error

    def embed(self, texts: list[str]) -> list[list[float]]:
        if self._raise_error:
            raise self._raise_error
        return self._vectors[: len(texts)]


# --- ExactMatchEvaluator ---


class TestExactMatchEvaluator:
    """Tests 2.1-2.3: ExactMatchEvaluator scoring."""

    def test_returns_1_for_identical_strings(self) -> None:
        """T2.1: Identical strings score 1.0."""
        evaluator = ExactMatchEvaluator()
        assert evaluator.score("hello", "hello") == 1.0

    def test_returns_0_for_different_strings(self) -> None:
        """T2.2: Different strings score 0.0."""
        evaluator = ExactMatchEvaluator()
        assert evaluator.score("hello", "world") == 0.0

    def test_is_case_sensitive(self) -> None:
        """T2.3: Case-sensitive comparison."""
        evaluator = ExactMatchEvaluator()
        assert evaluator.score("Hello", "hello") == 0.0


# --- ContainsEvaluator ---


class TestContainsEvaluator:
    """Tests 2.4-2.6: ContainsEvaluator scoring."""

    def test_returns_1_when_substring_present(self) -> None:
        """T2.4: Substring present scores 1.0."""
        evaluator = ContainsEvaluator()
        assert evaluator.score("hello", "say hello world") == 1.0

    def test_returns_0_when_substring_absent(self) -> None:
        """T2.5: Substring absent scores 0.0."""
        evaluator = ContainsEvaluator()
        assert evaluator.score("goodbye", "hello world") == 0.0

    def test_is_case_sensitive(self) -> None:
        """T2.6: Case-sensitive containment."""
        evaluator = ContainsEvaluator()
        assert evaluator.score("Hello", "hello world") == 0.0


# --- SemanticSimilarityEvaluator ---


class TestSemanticSimilarityEvaluator:
    """Tests 2.7-2.9: SemanticSimilarityEvaluator scoring."""

    def test_returns_float_in_range(self) -> None:
        """T2.7: Returns float in [0.0, 1.0] for known vectors."""
        # Two distinct but related vectors
        vec_a = [1.0, 0.0, 0.0]
        vec_b = [0.7, 0.7, 0.0]
        provider = StubEmbeddingProvider(vectors=[vec_a, vec_b])
        evaluator = SemanticSimilarityEvaluator(provider)

        result = evaluator.score("cat", "kitten")

        assert isinstance(result, float)
        assert 0.0 <= result <= 1.0

    def test_returns_1_for_identical_vectors(self) -> None:
        """T2.8: Identical vectors score 1.0."""
        vec = [1.0, 2.0, 3.0]
        provider = StubEmbeddingProvider(vectors=[vec, vec])
        evaluator = SemanticSimilarityEvaluator(provider)

        assert evaluator.score("same", "same") == 1.0

    def test_returns_0_on_provider_error(self) -> None:
        """T2.9: Provider error results in 0.0 score."""
        provider = StubEmbeddingProvider(raise_error=RuntimeError("fail"))
        evaluator = SemanticSimilarityEvaluator(provider)

        assert evaluator.score("a", "b") == 0.0


# --- Name Attribute ---


class TestEvaluatorNames:
    """Test 2.10: All evaluators have correct name attributes."""

    def test_all_evaluators_have_name(self) -> None:
        """T2.10: All evaluators have a name attribute."""
        assert ExactMatchEvaluator().name == "exact_match"
        assert ContainsEvaluator().name == "contains"

        provider = StubEmbeddingProvider(vectors=[[0.0], [0.0]])
        assert SemanticSimilarityEvaluator(provider).name == "semantic_similarity"
