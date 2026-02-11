"""Tests for Chat router."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from types import SimpleNamespace
from typing import Any

from fastapi.testclient import TestClient
from scripts.api.chat_store import ChatStore
from scripts.api.main import create_app


def _make_agent(agent_id: uuid.UUID | None = None) -> SimpleNamespace:
    return SimpleNamespace(
        id=agent_id or uuid.uuid4(),
        name="test-agent",
        description=None,
        status="draft",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
        deleted_at=None,
    )


class StubAgentRepo:
    def __init__(self, agents: list[Any] | None = None) -> None:
        self._agents = {a.id: a for a in (agents or [])}

    def get_by_id(self, id: uuid.UUID, include_deleted: bool = False) -> Any:
        return self._agents.get(id)


class StubGraphAgent:
    def __init__(self, response: str = "Hi there", should_fail: bool = False) -> None:
        self._response = response
        self._should_fail = should_fail
        self.reset_count = 0

    def send(self, message: str) -> str:
        if self._should_fail:
            raise RuntimeError("LLM error")
        return self._response

    def reset(self) -> None:
        self.reset_count += 1


def _create_test_client(
    agent_repo: StubAgentRepo | None = None,
    graph_agent_factory: Any = None,
    chat_store: ChatStore | None = None,
) -> TestClient:
    app = create_app()

    from scripts.api.dependencies import (
        get_agent_repo,
        get_chat_store,
        get_graph_agent_factory,
    )

    if agent_repo is not None:
        app.dependency_overrides[get_agent_repo] = lambda: agent_repo
    if graph_agent_factory is not None:
        app.dependency_overrides[get_graph_agent_factory] = lambda: graph_agent_factory
    if chat_store is not None:
        app.dependency_overrides[get_chat_store] = lambda: chat_store

    return TestClient(app)


class TestChatSessionCreate:
    """POST /api/chat/sessions."""

    def test_creates_session_returns_201(self):
        agent = _make_agent()
        agent_repo = StubAgentRepo(agents=[agent])
        store = ChatStore()

        client = _create_test_client(
            agent_repo=agent_repo,
            graph_agent_factory=lambda aid: StubGraphAgent(),
            chat_store=store,
        )

        response = client.post(
            "/api/chat/sessions",
            json={"agent_id": str(agent.id)},
        )

        assert response.status_code == 201
        body = response.json()
        assert "session_id" in body
        assert body["agent_id"] == str(agent.id)

    def test_returns_404_if_agent_not_found(self):
        agent_repo = StubAgentRepo()
        store = ChatStore()

        client = _create_test_client(
            agent_repo=agent_repo,
            graph_agent_factory=lambda aid: StubGraphAgent(),
            chat_store=store,
        )

        response = client.post(
            "/api/chat/sessions",
            json={"agent_id": str(uuid.uuid4())},
        )

        assert response.status_code == 404

    def test_returns_422_if_factory_raises(self):
        agent = _make_agent()
        agent_repo = StubAgentRepo(agents=[agent])
        store = ChatStore()

        def failing_factory(aid: Any) -> None:
            raise ValueError("No compiled graph")

        client = _create_test_client(
            agent_repo=agent_repo,
            graph_agent_factory=failing_factory,
            chat_store=store,
        )

        response = client.post(
            "/api/chat/sessions",
            json={"agent_id": str(agent.id)},
        )

        assert response.status_code == 422


class TestChatSendMessage:
    """POST /api/chat/sessions/{sid}/messages."""

    def test_sends_message_returns_response(self):
        store = ChatStore()
        graph_agent = StubGraphAgent(response="Hello back")
        session = store.create_session(agent_id=uuid.uuid4(), agent=graph_agent)

        client = _create_test_client(chat_store=store)

        response = client.post(
            f"/api/chat/sessions/{session.session_id}/messages",
            json={"message": "Hello"},
        )

        assert response.status_code == 200
        assert response.json()["response"] == "Hello back"

    def test_returns_404_if_session_not_found(self):
        store = ChatStore()
        client = _create_test_client(chat_store=store)

        response = client.post(
            "/api/chat/sessions/nonexistent/messages",
            json={"message": "Hello"},
        )

        assert response.status_code == 404

    def test_returns_502_if_agent_fails(self):
        store = ChatStore()
        graph_agent = StubGraphAgent(should_fail=True)
        session = store.create_session(agent_id=uuid.uuid4(), agent=graph_agent)

        client = _create_test_client(chat_store=store)

        response = client.post(
            f"/api/chat/sessions/{session.session_id}/messages",
            json={"message": "Hello"},
        )

        assert response.status_code == 502


class TestChatHistory:
    """GET /api/chat/sessions/{sid}/history."""

    def test_returns_chat_history(self):
        store = ChatStore()
        graph_agent = StubGraphAgent(response="Hi")
        session = store.create_session(agent_id=uuid.uuid4(), agent=graph_agent)
        store.send_message(session.session_id, "Hello")

        client = _create_test_client(chat_store=store)

        response = client.get(f"/api/chat/sessions/{session.session_id}/history")

        assert response.status_code == 200
        body = response.json()
        assert len(body["messages"]) == 2
        assert body["messages"][0]["role"] == "user"
        assert body["messages"][1]["role"] == "assistant"

    def test_returns_404_if_session_not_found(self):
        store = ChatStore()
        client = _create_test_client(chat_store=store)

        response = client.get("/api/chat/sessions/nonexistent/history")

        assert response.status_code == 404


class TestChatSessionDelete:
    """DELETE /api/chat/sessions/{sid}."""

    def test_deletes_session(self):
        store = ChatStore()
        session = store.create_session(agent_id=uuid.uuid4(), agent=StubGraphAgent())

        client = _create_test_client(chat_store=store)

        response = client.delete(f"/api/chat/sessions/{session.session_id}")

        assert response.status_code == 200
        assert response.json()["status"] == "deleted"

    def test_returns_404_if_session_not_found(self):
        store = ChatStore()
        client = _create_test_client(chat_store=store)

        response = client.delete("/api/chat/sessions/nonexistent")

        assert response.status_code == 404


class TestChatSessionReset:
    """POST /api/chat/sessions/{sid}/reset."""

    def test_resets_session(self):
        store = ChatStore()
        graph_agent = StubGraphAgent(response="Hi")
        session = store.create_session(agent_id=uuid.uuid4(), agent=graph_agent)
        store.send_message(session.session_id, "Hello")

        client = _create_test_client(chat_store=store)

        response = client.post(f"/api/chat/sessions/{session.session_id}/reset")

        assert response.status_code == 200
        assert response.json()["status"] == "reset"
        assert session.messages == []

    def test_returns_404_if_session_not_found(self):
        store = ChatStore()
        client = _create_test_client(chat_store=store)

        response = client.post("/api/chat/sessions/nonexistent/reset")

        assert response.status_code == 404
