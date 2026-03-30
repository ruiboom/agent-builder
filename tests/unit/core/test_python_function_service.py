"""Tests for PythonFunctionService — versioning, execution, and validation."""

import uuid

import pytest
from scripts.core.python_function.service import PythonFunctionService
from scripts.storage.exceptions import EntityNotFoundError
from scripts.storage.repositories.agent import AgentRepository
from scripts.storage.repositories.python_function import PythonFunctionRepository


@pytest.fixture()
def fn_setup(db_session):
    """Create an Agent, PythonFunctionRepository, and PythonFunctionService."""
    agent_repo = AgentRepository(db_session)
    fn_repo = PythonFunctionRepository(db_session)
    agent = agent_repo.create(name="test-agent", status="draft")
    service = PythonFunctionService(fn_repo)
    return service, agent, fn_repo, db_session


class TestPythonFunctionServiceVersioning:
    """Tests for PythonFunctionService version management methods."""

    def test_create_version_auto_increments_version_number(self, fn_setup):
        """Creating 3 versions produces version numbers 1, 2, 3."""
        service, agent, _repo, _session = fn_setup

        code = "def run(state):\n    return state\n"
        v1 = service.create_version(agent.id, "transform", code)
        v2 = service.create_version(agent.id, "transform", code)
        v3 = service.create_version(agent.id, "transform", code)

        assert v1.version == 1
        assert v2.version == 2
        assert v3.version == 3

    def test_create_version_starts_at_version_1(self, fn_setup):
        """First version for a new agent+name starts at 1."""
        service, agent, _repo, _session = fn_setup

        code = "def run(state):\n    return state\n"
        fn = service.create_version(agent.id, "new-fn", code)

        assert fn.version == 1

    def test_activate_deactivates_other_versions(self, fn_setup):
        """Activating version 2 deactivates versions 1 and 3."""
        service, agent, fn_repo, db_session = fn_setup

        v1 = service.create_version(agent.id, "transform", "v1")
        v2 = service.create_version(agent.id, "transform", "v2")
        v3 = service.create_version(agent.id, "transform", "v3")

        service.activate(v2.id)

        db_session.expire_all()
        refreshed_v1 = fn_repo.get_by_id(v1.id)
        refreshed_v2 = fn_repo.get_by_id(v2.id)
        refreshed_v3 = fn_repo.get_by_id(v3.id)
        assert refreshed_v1 is not None and refreshed_v1.is_active is False
        assert refreshed_v2 is not None and refreshed_v2.is_active is True
        assert refreshed_v3 is not None and refreshed_v3.is_active is False

    def test_activate_is_idempotent(self, fn_setup):
        """Activating an already-active version raises no error."""
        service, agent, fn_repo, db_session = fn_setup

        fn = service.create_version(agent.id, "transform", "code")
        service.activate(fn.id)
        service.activate(fn.id)

        db_session.expire_all()
        refreshed = fn_repo.get_by_id(fn.id)
        assert refreshed is not None and refreshed.is_active is True

    def test_rollback_activates_previous_version(self, fn_setup):
        """Rolling back to version 1 activates it, deactivates others."""
        service, agent, fn_repo, db_session = fn_setup

        v1 = service.create_version(agent.id, "transform", "v1")
        v2 = service.create_version(agent.id, "transform", "v2")
        v3 = service.create_version(agent.id, "transform", "v3")

        service.rollback(agent.id, "transform", version=1)

        db_session.expire_all()
        refreshed_v1 = fn_repo.get_by_id(v1.id)
        refreshed_v2 = fn_repo.get_by_id(v2.id)
        refreshed_v3 = fn_repo.get_by_id(v3.id)
        assert refreshed_v1 is not None and refreshed_v1.is_active is True
        assert refreshed_v2 is not None and refreshed_v2.is_active is False
        assert refreshed_v3 is not None and refreshed_v3.is_active is False

    def test_rollback_raises_entity_not_found_for_nonexistent_version(self, fn_setup):
        """Rolling back to version 99 raises EntityNotFoundError."""
        service, agent, _repo, _session = fn_setup

        service.create_version(agent.id, "transform", "v1")

        with pytest.raises(EntityNotFoundError):
            service.rollback(agent.id, "transform", version=99)


class TestPythonFunctionServiceExecution:
    """Tests for PythonFunctionService.execute method."""

    def test_execute_runs_valid_function(self, fn_setup):
        """Execute a function that appends a message."""
        service, agent, _repo, _session = fn_setup

        code = (
            "def run(state):\n"
            "    state['messages'].append({'role': 'assistant', 'content': 'Hello!'})\n"
            "    state['current_response'] = 'Hello!'\n"
            "    return state\n"
        )
        fn = service.create_version(agent.id, "greeter", code)

        state = {
            "messages": [{"role": "user", "content": "hi"}],
            "current_response": "",
        }
        result = service.execute(fn.id, state)

        assert len(result["messages"]) == 2
        assert result["messages"][1]["content"] == "Hello!"
        assert result["current_response"] == "Hello!"

    def test_execute_raises_entity_not_found(self, fn_setup):
        """Execute with non-existent function_id raises EntityNotFoundError."""
        service, _agent, _repo, _session = fn_setup

        state = {"messages": [], "current_response": ""}
        with pytest.raises(EntityNotFoundError):
            service.execute(uuid.uuid4(), state)

    def test_execute_raises_value_error_when_no_run_function(self, fn_setup):
        """Execute code that doesn't define run() raises ValueError."""
        service, agent, _repo, _session = fn_setup

        fn = service.create_version(agent.id, "bad", "x = 1\n")

        state = {"messages": [], "current_response": ""}
        with pytest.raises(ValueError, match="must define"):
            service.execute(fn.id, state)

    def test_execute_raises_value_error_for_invalid_return(self, fn_setup):
        """Execute function returning invalid state raises ValueError."""
        service, agent, _repo, _session = fn_setup

        code = "def run(state):\n    return 'not a dict'\n"
        fn = service.create_version(agent.id, "bad-return", code)

        state = {"messages": [], "current_response": ""}
        with pytest.raises(ValueError, match="messages"):
            service.execute(fn.id, state)

    def test_execute_propagates_runtime_errors(self, fn_setup):
        """Runtime errors in user code propagate naturally."""
        service, agent, _repo, _session = fn_setup

        code = "def run(state):\n    raise RuntimeError('boom')\n"
        fn = service.create_version(agent.id, "exploder", code)

        state = {"messages": [], "current_response": ""}
        with pytest.raises(RuntimeError, match="boom"):
            service.execute(fn.id, state)


class TestPythonFunctionServiceValidation:
    """Tests for PythonFunctionService.validate_syntax method."""

    def test_validate_syntax_returns_empty_for_valid_code(self, fn_setup):
        """Valid code with def run returns no errors."""
        service, _agent, _repo, _session = fn_setup

        errors = service.validate_syntax("def run(state):\n    return state\n")

        assert errors == []

    def test_validate_syntax_returns_error_for_syntax_error(self, fn_setup):
        """Code with syntax error returns error message."""
        service, _agent, _repo, _session = fn_setup

        errors = service.validate_syntax("def run(state:\n")

        assert len(errors) > 0
        assert any("syntax" in e.lower() for e in errors)

    def test_validate_syntax_returns_error_when_no_run_defined(self, fn_setup):
        """Code without def run returns error."""
        service, _agent, _repo, _session = fn_setup

        errors = service.validate_syntax("def process(state):\n    return state\n")

        assert len(errors) > 0
        assert any("run" in e.lower() for e in errors)
