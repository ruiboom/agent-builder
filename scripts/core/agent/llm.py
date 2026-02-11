"""LLM provider protocol and LiteLLM implementation."""

from typing import Protocol, runtime_checkable

import litellm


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
        response = litellm.completion(
            model=model or self._model,
            messages=messages,
            temperature=temperature,
        )
        return response.choices[0].message.content  # type: ignore[no-any-return]
