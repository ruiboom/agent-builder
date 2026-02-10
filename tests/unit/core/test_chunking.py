"""Tests for ChunkingConfig and split_text — pure function text splitting."""

import pytest

from scripts.core.knowledge.chunking import ChunkingConfig, split_text


class TestSplitText:
    """Tests for the split_text function."""

    def test_splits_text_into_chunks_of_configured_size(self):
        """Test 7.1: 500 chars with chunk_size=200, overlap=0 produces 3 chunks (200, 200, 100)."""
        config = ChunkingConfig(chunk_size=200, chunk_overlap=0)
        text = "a" * 500

        chunks = split_text(text, config)

        assert len(chunks) == 3
        assert len(chunks[0]) == 200
        assert len(chunks[1]) == 200
        assert len(chunks[2]) == 100

    def test_applies_overlap_between_chunks(self):
        """Test 7.2: Chunks overlap by the configured number of characters."""
        config = ChunkingConfig(chunk_size=200, chunk_overlap=50)
        text = "".join(str(i % 10) for i in range(500))

        chunks = split_text(text, config)

        # Second chunk starts at position 150 (chunk_size - overlap)
        assert chunks[1][:50] == text[150:200]

    def test_returns_single_chunk_for_text_smaller_than_chunk_size(self):
        """Test 7.3: 100 chars with chunk_size=200 produces 1 chunk."""
        config = ChunkingConfig(chunk_size=200, chunk_overlap=0)
        text = "b" * 100

        chunks = split_text(text, config)

        assert len(chunks) == 1
        assert len(chunks[0]) == 100
        assert chunks[0] == text

    def test_handles_text_exactly_at_chunk_boundary(self):
        """Test 7.4: 400 chars with chunk_size=200, overlap=0 produces 2 chunks of 200."""
        config = ChunkingConfig(chunk_size=200, chunk_overlap=0)
        text = "c" * 400

        chunks = split_text(text, config)

        assert len(chunks) == 2
        assert len(chunks[0]) == 200
        assert len(chunks[1]) == 200


class TestChunkingConfigValidation:
    """Tests for ChunkingConfig __post_init__ validation."""

    def test_rejects_chunk_size_zero(self):
        """Test 7.5: chunk_size=0 raises ValueError."""
        with pytest.raises(ValueError, match="chunk_size must be greater than 0"):
            ChunkingConfig(chunk_size=0, chunk_overlap=0)

    def test_rejects_overlap_equal_to_chunk_size(self):
        """Test 7.6: overlap >= chunk_size raises ValueError."""
        with pytest.raises(ValueError, match="chunk_overlap must be less than chunk_size"):
            ChunkingConfig(chunk_size=200, chunk_overlap=200)
