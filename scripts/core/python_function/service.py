"""Python function service — version management and runtime execution."""

from typing import Any
from uuid import UUID

from scripts.core.agent.types import AgentState
from scripts.models.python_function import PythonFunction
from scripts.storage.exceptions import EntityNotFoundError
from scripts.storage.repositories.python_function import PythonFunctionRepository


class PythonFunctionService:
    """Manages Python function versions and executes them at runtime."""

    def __init__(self, python_function_repo: PythonFunctionRepository) -> None:
        self._repo = python_function_repo

    def create_version(
        self,
        agent_id: UUID,
        name: str,
        code: str,
        description: str | None = None,
    ) -> PythonFunction:
        """Create a new function version with auto-incrementing version number."""
        existing = self._repo.list_versions(agent_id, name)
        next_version = max((f.version for f in existing), default=0) + 1

        fn = self._repo.create(
            agent_id=agent_id,
            name=name,
            code=code,
            description=description,
            version=next_version,
            is_active=True,
        )
        return fn  # type: ignore[return-value]

    def activate(self, function_id: UUID) -> PythonFunction:
        """Activate a function version, deactivating all others for same agent+name."""
        fn = self._repo.get_by_id(function_id)
        if fn is None:
            raise EntityNotFoundError(f"PythonFunction not found: {function_id}")

        versions = self._repo.list_versions(fn.agent_id, fn.name)  # type: ignore[attr-defined]
        for v in versions:
            if v.id != function_id and v.is_active:
                self._repo.update(v.id, is_active=False)

        if not fn.is_active:  # type: ignore[attr-defined]
            self._repo.update(function_id, is_active=True)

        return fn  # type: ignore[return-value]

    def rollback(self, agent_id: UUID, name: str, version: int) -> PythonFunction:
        """Rollback to a specific function version."""
        versions = self._repo.list_versions(agent_id, name)
        target = next((v for v in versions if v.version == version), None)
        if target is None:
            raise EntityNotFoundError(
                f"PythonFunction version {version} not found for "
                f"agent={agent_id}, name={name}"
            )
        return self.activate(target.id)

    def validate_syntax(self, code: str) -> list[str]:
        """Check code for syntax errors without executing.

        Returns an empty list if valid, or a list of error messages.
        """
        errors: list[str] = []

        try:
            compile(code, "<function>", "exec")
        except SyntaxError as exc:
            errors.append(f"Syntax error: {exc.msg} (line {exc.lineno})")
            return errors

        if "def run" not in code:
            errors.append("Code must define a 'def run(state)' function.")

        return errors

    def execute(self, function_id: UUID, state: AgentState) -> AgentState:
        """Load function code from DB, exec() it, call run(state), return result."""
        fn = self._repo.get_by_id(function_id)
        if fn is None:
            raise EntityNotFoundError(f"PythonFunction not found: {function_id}")

        namespace: dict[str, Any] = {"AgentState": AgentState}
        exec(fn.code, namespace)  # type: ignore[attr-defined]  # noqa: S102

        if "run" not in namespace:
            raise ValueError("Function code must define 'def run(state): ...'.")

        run_fn = namespace["run"]
        result = run_fn(state)

        if not isinstance(result, dict) or "messages" not in result:
            raise ValueError("Function must return a dict with 'messages' key.")

        return result  # type: ignore[return-value]
