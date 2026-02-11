"""FastAPI dependency functions — session, repos, services."""

import os
from collections.abc import Generator
from pathlib import Path
from typing import Any

from fastapi import Depends
from sqlalchemy.orm import Session

from scripts.core.graph.compiler import GraphCompiler
from scripts.core.graph.validator import GraphValidator
from scripts.core.prompt.service import PromptService
from scripts.models.graph import Edge, Node
from scripts.storage.database import get_engine, get_session_factory
from scripts.storage.repositories.agent import AgentRepository
from scripts.storage.repositories.base import BaseRepository
from scripts.storage.repositories.document import DocumentRepository
from scripts.storage.repositories.graph import GraphRepository
from scripts.storage.repositories.knowledge import KnowledgeRepository
from scripts.storage.repositories.prompt import PromptRepository
from scripts.storage.repositories.test_case import TestCaseRepository
from scripts.storage.repositories.test_result import TestResultRepository
from scripts.storage.repositories.test_run import TestRunRepository
from scripts.storage.repositories.testing import TestingRepository


class NodeRepository(BaseRepository):
    """Repository for Node CRUD operations."""

    model = Node  # type: ignore[assignment]


class EdgeRepository(BaseRepository):
    """Repository for Edge CRUD operations."""

    model = Edge  # type: ignore[assignment]


# --- Upload Directory ---


def get_upload_dir() -> Path:
    """Provide the upload directory path, creating it if needed."""
    upload_dir = Path(os.environ.get("UPLOAD_DIR", "./uploads"))
    upload_dir.mkdir(parents=True, exist_ok=True)
    return upload_dir


# --- Session ---


def get_session() -> Generator[Session, None, None]:
    """Yield a SQLAlchemy session, committing on success or rolling back on error."""
    engine = get_engine()
    factory = get_session_factory(engine)
    session = factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


# --- Repositories ---


def get_agent_repo(
    session: Session = Depends(get_session),
) -> AgentRepository:
    """Provide an AgentRepository."""
    return AgentRepository(session=session)


def get_graph_repo(
    session: Session = Depends(get_session),
) -> GraphRepository:
    """Provide a GraphRepository."""
    return GraphRepository(session=session)


def get_node_repo(
    session: Session = Depends(get_session),
) -> NodeRepository:
    """Provide a NodeRepository."""
    return NodeRepository(session=session)


def get_edge_repo(
    session: Session = Depends(get_session),
) -> EdgeRepository:
    """Provide an EdgeRepository."""
    return EdgeRepository(session=session)


def get_knowledge_repo(
    session: Session = Depends(get_session),
) -> KnowledgeRepository:
    """Provide a KnowledgeRepository."""
    return KnowledgeRepository(session=session)


def get_document_repo(
    session: Session = Depends(get_session),
) -> DocumentRepository:
    """Provide a DocumentRepository."""
    return DocumentRepository(session=session)


def get_prompt_repo(
    session: Session = Depends(get_session),
) -> PromptRepository:
    """Provide a PromptRepository."""
    return PromptRepository(session=session)


# --- Services ---


def get_graph_validator(
    graph_repo: GraphRepository = Depends(get_graph_repo),
) -> GraphValidator:
    """Provide a GraphValidator."""
    return GraphValidator(graph_repo=graph_repo)


def get_graph_compiler(
    validator: GraphValidator = Depends(get_graph_validator),
    graph_repo: GraphRepository = Depends(get_graph_repo),
) -> GraphCompiler:
    """Provide a GraphCompiler."""
    return GraphCompiler(validator=validator, graph_repo=graph_repo)


def get_prompt_service(
    prompt_repo: PromptRepository = Depends(get_prompt_repo),
) -> PromptService:
    """Provide a PromptService."""
    return PromptService(prompt_repo=prompt_repo)


def get_knowledge_pipeline(
    document_repo: DocumentRepository = Depends(get_document_repo),
    knowledge_repo: KnowledgeRepository = Depends(get_knowledge_repo),
) -> Any:
    """Provide a KnowledgePipeline."""
    from scripts.core.knowledge.chunking import ChunkingConfig
    from scripts.core.knowledge.embedding import SentenceTransformerProvider
    from scripts.core.knowledge.pipeline import KnowledgePipeline

    embedding_provider = SentenceTransformerProvider()
    config = ChunkingConfig(chunk_size=512, chunk_overlap=50)
    return KnowledgePipeline(
        document_repo=document_repo,
        knowledge_repo=knowledge_repo,
        embedding_provider=embedding_provider,
        config=config,
    )


# --- Testing Repositories ---


def get_testing_repo(
    session: Session = Depends(get_session),
) -> TestingRepository:
    """Provide a TestingRepository (for TestSet)."""
    return TestingRepository(session=session)


def get_test_case_repo(
    session: Session = Depends(get_session),
) -> TestCaseRepository:
    """Provide a TestCaseRepository."""
    return TestCaseRepository(session=session)


def get_test_run_repo(
    session: Session = Depends(get_session),
) -> TestRunRepository:
    """Provide a TestRunRepository."""
    return TestRunRepository(session=session)


def get_test_result_repo(
    session: Session = Depends(get_session),
) -> TestResultRepository:
    """Provide a TestResultRepository."""
    return TestResultRepository(session=session)


# --- Testing Services ---


def get_test_runner(
    test_run_repo: TestRunRepository = Depends(get_test_run_repo),
    test_result_repo: TestResultRepository = Depends(get_test_result_repo),
    test_case_repo: TestCaseRepository = Depends(get_test_case_repo),
    testing_repo: TestingRepository = Depends(get_testing_repo),
) -> Any:
    """Provide a TestRunner."""
    from scripts.core.testing.runner import TestRunner

    return TestRunner(
        test_run_repo=test_run_repo,
        test_result_repo=test_result_repo,
        test_case_repo=test_case_repo,
        testing_repo=testing_repo,
    )


def get_test_set_generator(
    test_case_repo: TestCaseRepository = Depends(get_test_case_repo),
) -> Any:
    """Provide a TestSetGenerator."""
    from scripts.core.testing.generator import TestSetGenerator

    return TestSetGenerator(test_case_repo=test_case_repo)


def get_run_comparator(
    test_run_repo: TestRunRepository = Depends(get_test_run_repo),
    test_result_repo: TestResultRepository = Depends(get_test_result_repo),
) -> Any:
    """Provide a RunComparator."""
    from scripts.core.testing.comparison import RunComparator

    return RunComparator(
        test_run_repo=test_run_repo,
        test_result_repo=test_result_repo,
    )


def get_evaluator_registry() -> dict[str, Any]:
    """Provide the evaluator registry."""
    from scripts.core.testing.evaluators import ContainsEvaluator, ExactMatchEvaluator

    return {
        "exact_match": ExactMatchEvaluator(),
        "contains": ContainsEvaluator(),
    }


# --- Chat ---

_chat_store: Any = None


def get_chat_store() -> Any:
    """Provide the singleton ChatStore."""
    global _chat_store  # noqa: PLW0603
    if _chat_store is None:
        from scripts.api.chat_store import ChatStore

        _chat_store = ChatStore()
    return _chat_store


# --- Agent Factory ---


def get_graph_agent_factory() -> Any:
    """Provide a factory callable that creates GraphAgent instances.

    Returns a no-op factory by default. Override via dependency_overrides
    in tests or wire up a real compiler in production.
    """
    from scripts.core.agent.agent import GraphAgent

    def factory(agent_id: Any) -> GraphAgent:
        raise ValueError("No graph agent factory configured")

    return factory
