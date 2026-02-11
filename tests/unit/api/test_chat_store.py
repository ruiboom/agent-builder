"""Tests for in-memory chat session store."""

import uuid

import pytest
from scripts.api.chat_store import ChatSession, ChatStore
from scripts.storage.exceptions import EntityNotFoundError


class StubAgent:
    """Stub ConversationAgent for chat store tests."""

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


class TestChatStoreCreate:
    """Chat store session creation."""

    def test_creates_session_with_unique_id(self):
        store = ChatStore()
        agent = StubAgent()
        agent_id = uuid.uuid4()

        session = store.create_session(agent_id=agent_id, agent=agent)

        assert isinstance(session, ChatSession)
        assert session.agent_id == agent_id
        assert session.agent is agent
        assert session.messages == []
        assert session.session_id  # non-empty

    def test_creates_distinct_session_ids(self):
        store = ChatStore()
        s1 = store.create_session(agent_id=uuid.uuid4(), agent=StubAgent())
        s2 = store.create_session(agent_id=uuid.uuid4(), agent=StubAgent())

        assert s1.session_id != s2.session_id


class TestChatStoreGet:
    """Chat store session lookup."""

    def test_returns_existing_session(self):
        store = ChatStore()
        session = store.create_session(agent_id=uuid.uuid4(), agent=StubAgent())

        found = store.get_session(session.session_id)

        assert found is session

    def test_returns_none_for_missing_session(self):
        store = ChatStore()

        assert store.get_session("nonexistent") is None


class TestChatStoreDelete:
    """Chat store session deletion."""

    def test_deletes_existing_session(self):
        store = ChatStore()
        session = store.create_session(agent_id=uuid.uuid4(), agent=StubAgent())

        result = store.delete_session(session.session_id)

        assert result is True
        assert store.get_session(session.session_id) is None

    def test_returns_false_for_missing_session(self):
        store = ChatStore()

        assert store.delete_session("nonexistent") is False


class TestChatStoreSendMessage:
    """Chat store message sending."""

    def test_records_user_and_assistant_messages(self):
        store = ChatStore()
        agent = StubAgent(response="Hello back")
        session = store.create_session(agent_id=uuid.uuid4(), agent=agent)

        response = store.send_message(session.session_id, "Hello")

        assert response == "Hello back"
        assert len(session.messages) == 2
        assert session.messages[0] == {"role": "user", "content": "Hello"}
        assert session.messages[1] == {"role": "assistant", "content": "Hello back"}

    def test_raises_entity_not_found_for_missing_session(self):
        store = ChatStore()

        with pytest.raises(EntityNotFoundError):
            store.send_message("nonexistent", "Hello")

    def test_propagates_agent_error(self):
        store = ChatStore()
        agent = StubAgent(should_fail=True)
        session = store.create_session(agent_id=uuid.uuid4(), agent=agent)

        with pytest.raises(RuntimeError, match="LLM error"):
            store.send_message(session.session_id, "Hello")


class TestChatStoreReset:
    """Chat store session reset."""

    def test_clears_messages_and_resets_agent(self):
        store = ChatStore()
        agent = StubAgent(response="Hi")
        session = store.create_session(agent_id=uuid.uuid4(), agent=agent)
        store.send_message(session.session_id, "Hello")
        assert len(session.messages) == 2

        store.reset_session(session.session_id)

        assert session.messages == []
        assert agent.reset_count == 1

    def test_raises_entity_not_found_for_missing_session(self):
        store = ChatStore()

        with pytest.raises(EntityNotFoundError):
            store.reset_session("nonexistent")
