"""Prompt service — version management and Jinja2 template rendering."""

from typing import Any
from uuid import UUID

from scripts.models.prompt import Prompt
from scripts.storage.repositories.prompt import PromptRepository


class PromptService:
    """Manages prompt versions and renders Jinja2 templates."""

    def __init__(self, prompt_repo: PromptRepository) -> None:
        self._prompt_repo = prompt_repo

    def create_version(
        self,
        agent_id: UUID,
        name: str,
        content: str,
        variables: list[str],
    ) -> Prompt:
        """Create a new prompt version with auto-incrementing version number."""
        raise NotImplementedError

    def activate(self, prompt_id: UUID) -> Prompt:
        """Activate a prompt version, deactivating all others for same agent+name."""
        raise NotImplementedError

    def rollback(self, agent_id: UUID, name: str, version: int) -> Prompt:
        """Rollback to a specific prompt version."""
        raise NotImplementedError

    def render(self, prompt_id: UUID, variables: dict[str, Any]) -> str:
        """Render a prompt template with Jinja2 variable substitution."""
        raise NotImplementedError
