"""LLM provider protocol and LiteLLM implementation."""

import logging
import time
from typing import Protocol, runtime_checkable

import litellm

logger = logging.getLogger(__name__)


@runtime_checkable
class LLMProvider(Protocol):
    """Abstract interface for LLM completion calls."""

    def complete(
        self,
        messages: list[dict[str, str]],
        model: str | None = None,
        temperature: float = 0.7,
    ) -> str: ...


class LiteLLMProvider:
    """LLM provider implementation using LiteLLM."""

    def __init__(self, model: str, temperature: float = 0.7) -> None:
        self._model = model
        self._temperature = temperature

    def complete(
        self,
        messages: list[dict[str, str]],
        model: str | None = None,
        temperature: float = 0.7,
    ) -> str:
        used_model = model or self._model
        logger.info("LLM call: model=%s messages=%d", used_model, len(messages))
        start = time.monotonic()
        response = litellm.completion(
            model=used_model,
            messages=messages,
            temperature=temperature,
        )
        duration_ms = (time.monotonic() - start) * 1000
        content: str = response.choices[0].message.content  # type: ignore[union-attr]
        logger.info("LLM response: %d chars in %.0fms", len(content), duration_ms)
        return content
