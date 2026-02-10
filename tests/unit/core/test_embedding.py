"""Tests for SentenceTransformerProvider — embedding generation."""

import pytest

from scripts.core.knowledge.embedding import SentenceTransformerProvider


class TestSentenceTransformerProvider:
    """Tests for SentenceTransformerProvider.embed method."""

    def test_embed_returns_vectors_of_dimension_768(self):
        """Test 4.1: Embedding a single text returns a list with one vector of length 768."""
        provider = SentenceTransformerProvider()

        result = provider.embed(["hello world"])

        assert len(result) == 1
        assert len(result[0]) == 768

    def test_embed_handles_batch_input(self):
        """Test 4.2: Embedding multiple texts returns one vector per input text."""
        provider = SentenceTransformerProvider()

        result = provider.embed(["text one", "text two", "text three"])

        assert len(result) == 3
        for vector in result:
            assert len(vector) == 768

    def test_embed_raises_on_empty_input_list(self):
        """Test 4.3: Passing an empty list raises ValueError."""
        provider = SentenceTransformerProvider()

        with pytest.raises(ValueError):
            provider.embed([])
