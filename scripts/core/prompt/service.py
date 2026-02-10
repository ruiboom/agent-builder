"""Prompt service — version management and Jinja2 template rendering."""

from typing import Any
from uuid import UUID

import jinja2

from scripts.models.prompt import Prompt
from scripts.storage.exceptions import EntityNotFoundError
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
        existing = self._prompt_repo.list_versions(agent_id, name)
        next_version = max((p.version for p in existing), default=0) + 1

        prompt = self._prompt_repo.create(
            agent_id=agent_id,
            name=name,
            content=content,
            variables=variables,
            version=next_version,
            is_active=True,
        )
        return prompt  # type: ignore[return-value]

    def activate(self, prompt_id: UUID) -> Prompt:
        """Activate a prompt version, deactivating all others for same agent+name."""
        prompt = self._prompt_repo.get_by_id(prompt_id)
        if prompt is None:
            raise EntityNotFoundError(f"Prompt not found: {prompt_id}")

        versions = self._prompt_repo.list_versions(prompt.agent_id, prompt.name)  # type: ignore[attr-defined]
        for v in versions:
            if v.id != prompt_id and v.is_active:
                self._prompt_repo.update(v.id, is_active=False)

        if not prompt.is_active:  # type: ignore[attr-defined]
            self._prompt_repo.update(prompt_id, is_active=True)

        return prompt  # type: ignore[return-value]

    def rollback(self, agent_id: UUID, name: str, version: int) -> Prompt:
        """Rollback to a specific prompt version."""
        versions = self._prompt_repo.list_versions(agent_id, name)
        target = next((v for v in versions if v.version == version), None)
        if target is None:
            raise EntityNotFoundError(
                f"Prompt version {version} not found for agent={agent_id}, name={name}"
            )
        return self.activate(target.id)

    def render(self, prompt_id: UUID, variables: dict[str, Any]) -> str:
        """Render a prompt template with Jinja2 variable substitution."""
        prompt = self._prompt_repo.get_by_id(prompt_id)
        if prompt is None:
            raise EntityNotFoundError(f"Prompt not found: {prompt_id}")

        env = jinja2.Environment(undefined=jinja2.StrictUndefined)
        template = env.from_string(prompt.content)  # type: ignore[attr-defined]
        return template.render(**variables)
