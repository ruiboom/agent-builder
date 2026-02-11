"""Tests for LLMProvider protocol and LiteLLMProvider implementation."""

from unittest.mock import MagicMock, patch

import pytest
from scripts.core.agent.llm import LiteLLMProvider, LLMProvider


class TestLLMProviderProtocol:
    """Test 1.7: LLMProvider protocol is runtime-checkable."""

    def test_litellm_provider_satisfies_protocol(self):
        provider = LiteLLMProvider(model="gpt-4o")
        assert isinstance(provider, LLMProvider)


class TestLiteLLMProviderComplete:
    """Tests 1.1-1.6: LiteLLMProvider.complete behaviour."""

    def test_calls_litellm_completion_with_correct_parameters(self):
        """Test 1.1: Calls litellm.completion with model, messages, temperature."""
        provider = LiteLLMProvider(model="gpt-4o")
        messages = [{"role": "user", "content": "hello"}]

        with patch("scripts.core.agent.llm.litellm") as mock_litellm:
            mock_response = MagicMock()
            mock_response.choices = [MagicMock(message=MagicMock(content="hi"))]
            mock_litellm.completion.return_value = mock_response

            provider.complete(messages=messages)

            mock_litellm.completion.assert_called_once_with(
                model="gpt-4o",
                messages=messages,
                temperature=0.7,
            )

    def test_extracts_response_text(self):
        """Test 1.2: Extracts content from litellm response."""
        provider = LiteLLMProvider(model="gpt-4o")

        with patch("scripts.core.agent.llm.litellm") as mock_litellm:
            mock_response = MagicMock()
            mock_response.choices = [MagicMock(message=MagicMock(content="hi there"))]
            mock_litellm.completion.return_value = mock_response

            result = provider.complete(messages=[{"role": "user", "content": "hello"}])
            assert result == "hi there"

    def test_uses_default_model_from_constructor(self):
        """Test 1.3: Uses model specified in constructor."""
        provider = LiteLLMProvider(model="gpt-4o")

        with patch("scripts.core.agent.llm.litellm") as mock_litellm:
            mock_response = MagicMock()
            mock_response.choices = [MagicMock(message=MagicMock(content="ok"))]
            mock_litellm.completion.return_value = mock_response

            provider.complete(messages=[{"role": "user", "content": "hi"}])

            call_kwargs = mock_litellm.completion.call_args
            assert call_kwargs[1]["model"] == "gpt-4o" or call_kwargs[0][0] == "gpt-4o"

    def test_allows_model_override_per_call(self):
        """Test 1.4: Model can be overridden per call."""
        provider = LiteLLMProvider(model="gpt-4o")

        with patch("scripts.core.agent.llm.litellm") as mock_litellm:
            mock_response = MagicMock()
            mock_response.choices = [MagicMock(message=MagicMock(content="ok"))]
            mock_litellm.completion.return_value = mock_response

            provider.complete(
                messages=[{"role": "user", "content": "hi"}],
                model="claude-sonnet-4-5-20250929",
            )

            mock_litellm.completion.assert_called_once()
            call_kwargs = mock_litellm.completion.call_args[1]
            assert call_kwargs["model"] == "claude-sonnet-4-5-20250929"

    def test_passes_temperature_parameter(self):
        """Test 1.5: Temperature parameter passed to litellm."""
        provider = LiteLLMProvider(model="gpt-4o")

        with patch("scripts.core.agent.llm.litellm") as mock_litellm:
            mock_response = MagicMock()
            mock_response.choices = [MagicMock(message=MagicMock(content="ok"))]
            mock_litellm.completion.return_value = mock_response

            provider.complete(
                messages=[{"role": "user", "content": "hi"}],
                temperature=0.0,
            )

            call_kwargs = mock_litellm.completion.call_args[1]
            assert call_kwargs["temperature"] == 0.0

    def test_raises_on_litellm_error(self):
        """Test 1.6: LiteLLM errors propagate."""
        provider = LiteLLMProvider(model="gpt-4o")

        with patch("scripts.core.agent.llm.litellm") as mock_litellm:
            mock_litellm.completion.side_effect = RuntimeError("API error")

            with pytest.raises(RuntimeError, match="API error"):
                provider.complete(messages=[{"role": "user", "content": "hi"}])
