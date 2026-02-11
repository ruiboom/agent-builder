"""Tests for FastAPI dependency functions."""

from unittest.mock import MagicMock, patch

from scripts.api.dependencies import (
    get_agent_repo,
    get_chat_store,
    get_evaluator_registry,
    get_prompt_service,
    get_run_comparator,
    get_session,
    get_test_case_repo,
    get_test_result_repo,
    get_test_run_repo,
    get_test_runner,
    get_test_set_generator,
    get_testing_repo,
)


class TestGetSession:
    """Test 12.1: Session lifecycle."""

    def test_yields_session_and_closes(self):
        """Test 12.1: get_session yields a session and closes it."""
        mock_session = MagicMock()
        mock_factory = MagicMock(return_value=mock_session)
        mock_engine = MagicMock()

        with (
            patch(
                "scripts.api.dependencies.get_engine",
                return_value=mock_engine,
            ),
            patch(
                "scripts.api.dependencies.get_session_factory",
                return_value=mock_factory,
            ),
        ):
            gen = get_session()
            session = next(gen)

            assert session is mock_session

            try:
                next(gen)
            except StopIteration:
                pass

            mock_session.close.assert_called_once()


class TestGetAgentRepo:
    """Test 12.2: Agent repository dependency."""

    def test_returns_agent_repository_with_session(self):
        """Test 12.2: get_agent_repo returns AgentRepository."""
        mock_session = MagicMock()

        repo = get_agent_repo(session=mock_session)

        from scripts.storage.repositories.agent import AgentRepository

        assert isinstance(repo, AgentRepository)


class TestGetPromptService:
    """Test 12.3: Prompt service dependency."""

    def test_returns_prompt_service_with_repo(self):
        """Test 12.3: get_prompt_service returns PromptService."""
        mock_repo = MagicMock()

        service = get_prompt_service(prompt_repo=mock_repo)

        from scripts.core.prompt.service import PromptService

        assert isinstance(service, PromptService)


class TestGetTestingRepo:
    """Testing repository dependency."""

    def test_returns_testing_repository_with_session(self):
        mock_session = MagicMock()
        repo = get_testing_repo(session=mock_session)

        from scripts.storage.repositories.testing import TestingRepository

        assert isinstance(repo, TestingRepository)


class TestGetTestCaseRepo:
    """Test case repository dependency."""

    def test_returns_test_case_repository_with_session(self):
        mock_session = MagicMock()
        repo = get_test_case_repo(session=mock_session)

        from scripts.storage.repositories.test_case import TestCaseRepository

        assert isinstance(repo, TestCaseRepository)


class TestGetTestRunRepo:
    """Test run repository dependency."""

    def test_returns_test_run_repository_with_session(self):
        mock_session = MagicMock()
        repo = get_test_run_repo(session=mock_session)

        from scripts.storage.repositories.test_run import TestRunRepository

        assert isinstance(repo, TestRunRepository)


class TestGetTestResultRepo:
    """Test result repository dependency."""

    def test_returns_test_result_repository_with_session(self):
        mock_session = MagicMock()
        repo = get_test_result_repo(session=mock_session)

        from scripts.storage.repositories.test_result import TestResultRepository

        assert isinstance(repo, TestResultRepository)


class TestGetTestRunner:
    """Test runner dependency."""

    def test_returns_test_runner_with_repos(self):
        mock_repos = [MagicMock() for _ in range(4)]
        runner = get_test_runner(
            test_run_repo=mock_repos[0],
            test_result_repo=mock_repos[1],
            test_case_repo=mock_repos[2],
            testing_repo=mock_repos[3],
        )

        from scripts.core.testing.runner import TestRunner

        assert isinstance(runner, TestRunner)


class TestGetTestSetGenerator:
    """Test set generator dependency."""

    def test_returns_generator_with_repo(self):
        mock_repo = MagicMock()
        generator = get_test_set_generator(test_case_repo=mock_repo)

        from scripts.core.testing.generator import TestSetGenerator

        assert isinstance(generator, TestSetGenerator)


class TestGetRunComparator:
    """Run comparator dependency."""

    def test_returns_comparator_with_repos(self):
        comparator = get_run_comparator(
            test_run_repo=MagicMock(),
            test_result_repo=MagicMock(),
        )

        from scripts.core.testing.comparison import RunComparator

        assert isinstance(comparator, RunComparator)


class TestGetEvaluatorRegistry:
    """Evaluator registry dependency."""

    def test_returns_dict_with_expected_keys(self):
        registry = get_evaluator_registry()

        assert isinstance(registry, dict)
        assert "exact_match" in registry
        assert "contains" in registry


class TestGetChatStore:
    """Chat store dependency."""

    def test_returns_chat_store_singleton(self):
        store1 = get_chat_store()
        store2 = get_chat_store()

        from scripts.api.chat_store import ChatStore

        assert isinstance(store1, ChatStore)
        assert store1 is store2
