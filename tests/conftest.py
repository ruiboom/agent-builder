import uuid
from collections.abc import Generator
from typing import Any

import pytest
from scripts.models import Base
from scripts.models.agent import Agent
from scripts.models.graph import Graph, Node
from scripts.models.knowledge import Document, KnowledgeBase
from scripts.models.testing import TestSet
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

TEST_DATABASE_URL = "postgresql://localhost:5432/ruiboom_test"


@pytest.fixture(scope="session")
def db_engine() -> Generator[Any, None, None]:
    """Session-scoped engine connected to test PostgreSQL with pgvector."""
    engine = create_engine(TEST_DATABASE_URL)
    with engine.connect() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.commit()
    Base.metadata.create_all(engine)
    yield engine
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture()
def db_session(db_engine: Any) -> Generator[Session, None, None]:
    """Function-scoped session that rolls back after each test."""
    connection = db_engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection)
    yield session
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture()
def create_agent(db_session: Session) -> Any:
    """Factory fixture for creating Agent entities."""

    def _create(
        name: str | None = None,
        status: str = "draft",
        description: str | None = None,
    ) -> Agent:
        agent = Agent(
            name=name or f"agent-{uuid.uuid4().hex[:8]}",
            status=status,
            description=description,
        )
        db_session.add(agent)
        db_session.flush()
        return agent

    return _create


@pytest.fixture()
def create_graph(db_session: Session, create_agent: Any) -> Any:
    """Factory fixture for creating Graph entities."""

    def _create(
        agent_id: uuid.UUID | None = None,
        name: str = "test-graph",
    ) -> Graph:
        if agent_id is None:
            agent = create_agent()
            agent_id = agent.id
        graph = Graph(name=name, agent_id=agent_id)
        db_session.add(graph)
        db_session.flush()
        return graph

    return _create


@pytest.fixture()
def create_node(db_session: Session, create_graph: Any) -> Any:
    """Factory fixture for creating Node entities."""

    def _create(
        graph_id: uuid.UUID | None = None,
        name: str = "test-node",
        node_type: str = "entry",
        configuration: dict[str, Any] | None = None,
    ) -> Node:
        if graph_id is None:
            graph = create_graph()
            graph_id = graph.id
        node = Node(
            graph_id=graph_id,
            name=name,
            node_type=node_type,
            configuration=configuration or {},
        )
        db_session.add(node)
        db_session.flush()
        return node

    return _create


@pytest.fixture()
def create_knowledge_base(db_session: Session, create_agent: Any) -> Any:
    """Factory fixture for creating KnowledgeBase entities."""

    def _create(
        agent_id: uuid.UUID | None = None,
        name: str = "test-kb",
    ) -> KnowledgeBase:
        if agent_id is None:
            agent = create_agent()
            agent_id = agent.id
        kb = KnowledgeBase(name=name, agent_id=agent_id)
        db_session.add(kb)
        db_session.flush()
        return kb

    return _create


@pytest.fixture()
def create_document(db_session: Session, create_knowledge_base: Any) -> Any:
    """Factory fixture for creating Document entities."""

    def _create(
        knowledge_base_id: uuid.UUID | None = None,
        name: str = "test-doc.md",
        source: str = "/path/test-doc.md",
        status: str = "pending",
    ) -> Document:
        if knowledge_base_id is None:
            kb = create_knowledge_base()
            knowledge_base_id = kb.id
        doc = Document(
            knowledge_base_id=knowledge_base_id,
            name=name,
            source=source,
            status=status,
        )
        db_session.add(doc)
        db_session.flush()
        return doc

    return _create


@pytest.fixture()
def create_test_set(db_session: Session, create_agent: Any) -> Any:
    """Factory fixture for creating TestSet entities."""

    def _create(
        agent_id: uuid.UUID | None = None,
        name: str = "test-set",
    ) -> TestSet:
        if agent_id is None:
            agent = create_agent()
            agent_id = agent.id
        ts = TestSet(name=name, agent_id=agent_id)
        db_session.add(ts)
        db_session.flush()
        return ts

    return _create
