"""Tests for PromptService — version management and Jinja2 template rendering."""

import uuid

import pytest
from scripts.core.prompt.service import PromptService
from scripts.storage.exceptions import EntityNotFoundError
from scripts.storage.repositories.agent import AgentRepository
from scripts.storage.repositories.prompt import PromptRepository


@pytest.fixture()
def prompt_setup(db_session):
    """Create an Agent, PromptRepository, and PromptService for testing."""
    agent_repo = AgentRepository(db_session)
    prompt_repo = PromptRepository(db_session)
    agent = agent_repo.create(name="test-agent", status="draft")
    service = PromptService(prompt_repo)
    return service, agent, prompt_repo, db_session


class TestPromptServiceVersioning:
    """Tests for PromptService version management methods."""

    def test_create_version_auto_increments_version_number(self, prompt_setup):
        """Test 6.1: Creating 3 versions produces version numbers 1, 2, 3."""
        service, agent, _repo, _session = prompt_setup

        v1 = service.create_version(agent.id, "system", "content v1", [])
        v2 = service.create_version(agent.id, "system", "content v2", [])
        v3 = service.create_version(agent.id, "system", "content v3", [])

        assert v1.version == 1
        assert v2.version == 2
        assert v3.version == 3

    def test_create_version_starts_at_version_1(self, prompt_setup):
        """Test 6.2: First version for a new agent+name starts at 1."""
        service, agent, _repo, _session = prompt_setup

        prompt = service.create_version(agent.id, "greeting", "Hello", [])

        assert prompt.version == 1

    def test_activate_deactivates_other_versions(self, prompt_setup):
        """Test 6.3: Activating version 2 deactivates versions 1 and 3."""
        service, agent, prompt_repo, db_session = prompt_setup

        v1 = service.create_version(agent.id, "system", "v1", [])
        v2 = service.create_version(agent.id, "system", "v2", [])
        v3 = service.create_version(agent.id, "system", "v3", [])

        service.activate(v2.id)

        db_session.expire_all()
        refreshed_v1 = prompt_repo.get_by_id(v1.id)
        refreshed_v2 = prompt_repo.get_by_id(v2.id)
        refreshed_v3 = prompt_repo.get_by_id(v3.id)
        assert refreshed_v1 is not None and refreshed_v1.is_active is False
        assert refreshed_v2 is not None and refreshed_v2.is_active is True
        assert refreshed_v3 is not None and refreshed_v3.is_active is False

    def test_activate_is_idempotent(self, prompt_setup):
        """Test 6.4: Activating an already-active version raises no error."""
        service, agent, prompt_repo, db_session = prompt_setup

        prompt = service.create_version(agent.id, "system", "content", [])
        service.activate(prompt.id)
        service.activate(prompt.id)

        db_session.expire_all()
        refreshed = prompt_repo.get_by_id(prompt.id)
        assert refreshed is not None and refreshed.is_active is True

    def test_rollback_activates_previous_version(self, prompt_setup):
        """Test 6.5: Rolling back to version 1 activates it, deactivates others."""
        service, agent, prompt_repo, db_session = prompt_setup

        v1 = service.create_version(agent.id, "system", "v1", [])
        v2 = service.create_version(agent.id, "system", "v2", [])
        v3 = service.create_version(agent.id, "system", "v3", [])

        service.rollback(agent.id, "system", version=1)

        db_session.expire_all()
        refreshed_v1 = prompt_repo.get_by_id(v1.id)
        refreshed_v2 = prompt_repo.get_by_id(v2.id)
        refreshed_v3 = prompt_repo.get_by_id(v3.id)
        assert refreshed_v1 is not None and refreshed_v1.is_active is True
        assert refreshed_v2 is not None and refreshed_v2.is_active is False
        assert refreshed_v3 is not None and refreshed_v3.is_active is False

    def test_rollback_raises_entity_not_found_for_nonexistent_version(
        self, prompt_setup
    ):
        """Test 6.6: Rolling back to version 99 raises EntityNotFoundError."""
        service, agent, _repo, _session = prompt_setup

        service.create_version(agent.id, "system", "v1", [])
        service.create_version(agent.id, "system", "v2", [])

        with pytest.raises(EntityNotFoundError):
            service.rollback(agent.id, "system", version=99)


class TestPromptServiceRendering:
    """Tests for PromptService.render method with Jinja2 templates."""

    def test_render_resolves_jinja2_variables(self, prompt_setup):
        """Test 6.7: Template 'Hello {{ name }}' renders to 'Hello Alice'."""
        service, agent, _repo, _session = prompt_setup

        prompt = service.create_version(
            agent.id, "greeting", "Hello {{ name }}", ["name"]
        )

        result = service.render(prompt.id, {"name": "Alice"})

        assert result == "Hello Alice"

    def test_render_resolves_jinja2_conditionals(self, prompt_setup):
        """Test 6.8: Template with if/else renders correct branch."""
        service, agent, _repo, _session = prompt_setup

        prompt = service.create_version(
            agent.id,
            "role",
            "{% if admin %}Admin{% else %}User{% endif %}",
            ["admin"],
        )

        result = service.render(prompt.id, {"admin": True})

        assert result == "Admin"

    def test_render_resolves_jinja2_loops(self, prompt_setup):
        """Test 6.9: Template with for loop iterates over list."""
        service, agent, _repo, _session = prompt_setup

        prompt = service.create_version(
            agent.id,
            "items",
            "{% for item in items %}{{ item }} {% endfor %}",
            ["items"],
        )

        result = service.render(prompt.id, {"items": ["a", "b"]})

        assert result == "a b "

    def test_render_raises_undefined_error_for_missing_variables(self, prompt_setup):
        """Test 6.10: Rendering with missing variables raises UndefinedError."""
        from jinja2 import UndefinedError

        service, agent, _repo, _session = prompt_setup

        prompt = service.create_version(
            agent.id, "greeting", "Hello {{ name }}", ["name"]
        )

        with pytest.raises(UndefinedError):
            service.render(prompt.id, {})

    def test_render_handles_template_with_no_variables(self, prompt_setup):
        """Test 6.11: Static template renders unchanged."""
        service, agent, _repo, _session = prompt_setup

        prompt = service.create_version(agent.id, "static", "Static prompt", [])

        result = service.render(prompt.id, {})

        assert result == "Static prompt"

    def test_render_raises_template_syntax_error_for_invalid_template(
        self, prompt_setup
    ):
        """Test 6.12: Malformed template raises TemplateSyntaxError."""
        from jinja2 import TemplateSyntaxError

        service, agent, _repo, _session = prompt_setup

        prompt = service.create_version(agent.id, "broken", "Hello {{ name", ["name"])

        with pytest.raises(TemplateSyntaxError):
            service.render(prompt.id, {"name": "Alice"})

    def test_raises_entity_not_found_for_nonexistent_prompt(self, db_session):
        """Test 6.13: render with non-existent prompt ID raises EntityNotFoundError."""
        prompt_repo = PromptRepository(db_session)
        service = PromptService(prompt_repo)

        with pytest.raises(EntityNotFoundError):
            service.render(uuid.uuid4(), {})
