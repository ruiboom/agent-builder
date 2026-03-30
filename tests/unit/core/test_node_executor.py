"""Tests for NodeExecutor — builds real node functions for compiled graphs."""

from types import SimpleNamespace
from typing import Any

import pytest
from scripts.core.agent.executor import NodeExecutor
from scripts.core.agent.types import AgentState


class StubLLMProvider:
    """Stub LLM provider returning canned responses."""

    def __init__(self, response: str = "stub response") -> None:
        self._response = response
        self.last_messages: list[dict[str, str]] = []

    def complete(
        self,
        messages: list[dict[str, str]],
        model: str | None = None,
        temperature: float = 0.7,
    ) -> str:
        self.last_messages = messages
        return self._response


class StubPromptService:
    """Stub prompt service for node executor tests."""

    def __init__(self, rendered: str = "You are a bot") -> None:
        self._rendered = rendered
        self.render_called = False
        self.last_prompt_id: Any = None
        self.last_variables: dict[str, Any] = {}

    def render(self, prompt_id: Any, variables: dict[str, Any]) -> str:
        self.render_called = True
        self.last_prompt_id = prompt_id
        self.last_variables = variables
        return self._rendered


class StubVectorSearch:
    """Stub vector search for node executor tests."""

    def __init__(self, chunks: list[Any] | None = None) -> None:
        self._chunks = chunks or []
        self.search_called = False

    def search(
        self,
        query_embedding: list[float],
        knowledge_base_id: Any,
        limit: int = 10,
    ) -> list[Any]:
        self.search_called = True
        return self._chunks


class StubEmbeddingProvider:
    """Stub embedding provider for node executor tests."""

    def embed(self, texts: list[str]) -> list[list[float]]:
        return [[0.1] * 768 for _ in texts]


class StubPythonFunctionService:
    """Stub Python function service for node executor tests."""

    def __init__(self, result: AgentState | None = None) -> None:
        self._result = result
        self.execute_called = False
        self.last_function_id: Any = None

    def execute(self, function_id: Any, state: AgentState) -> AgentState:
        self.execute_called = True
        self.last_function_id = function_id
        if self._result is not None:
            return self._result
        return state


class TestNodeExecutor:
    """Tests 2.1-2.7: NodeExecutor builds real node functions."""

    def test_creates_node_function_that_calls_llm_with_rendered_prompt(self):
        """Test 2.1: Node function renders prompt and calls LLM."""
        import uuid

        prompt_id = uuid.uuid4()
        llm = StubLLMProvider(response="hello")
        prompt_svc = StubPromptService(rendered="You are a bot")

        executor = NodeExecutor(
            prompt_service=prompt_svc,
            vector_search=None,
            llm_provider=llm,
            embedding_provider=None,
        )

        node = SimpleNamespace(
            name="llm-node",
            configuration={"prompt_id": str(prompt_id)},
        )

        fn = executor.build_node_function(node)
        state: AgentState = {
            "messages": [{"role": "user", "content": "hi"}],
            "current_response": "",
        }

        result = fn(state)

        assert prompt_svc.render_called
        assert llm.last_messages[0]["role"] == "system"
        assert "You are a bot" in llm.last_messages[0]["content"]
        assert result["current_response"] == "hello"

    def test_node_function_includes_conversation_history(self):
        """Test 2.2: Conversation history included in LLM call."""
        llm = StubLLMProvider(response="fine thanks")
        executor = NodeExecutor(
            prompt_service=StubPromptService(),
            vector_search=None,
            llm_provider=llm,
            embedding_provider=None,
        )

        node = SimpleNamespace(
            name="llm-node",
            configuration={},
        )

        fn = executor.build_node_function(node)
        state: AgentState = {
            "messages": [
                {"role": "user", "content": "hi"},
                {"role": "assistant", "content": "hey"},
                {"role": "user", "content": "how are you"},
            ],
            "current_response": "",
        }

        fn(state)

        # The LLM should receive the conversation history
        user_messages = [m for m in llm.last_messages if m["role"] == "user"]
        assert len(user_messages) >= 2

    def test_node_function_retrieves_knowledge_when_configured(self):
        """Test 2.3: Knowledge context retrieved when knowledge_base_id set."""
        import uuid

        kb_id = uuid.uuid4()
        chunk = SimpleNamespace(content="Relevant document text")
        vector_search = StubVectorSearch(chunks=[chunk])
        embedding = StubEmbeddingProvider()

        executor = NodeExecutor(
            prompt_service=StubPromptService(),
            vector_search=vector_search,
            llm_provider=StubLLMProvider(),
            embedding_provider=embedding,
        )

        node = SimpleNamespace(
            name="llm-node",
            configuration={"knowledge_base_id": str(kb_id)},
        )

        fn = executor.build_node_function(node)
        state: AgentState = {
            "messages": [{"role": "user", "content": "tell me about docs"}],
            "current_response": "",
        }

        fn(state)

        assert vector_search.search_called

    def test_node_function_skips_knowledge_when_no_kb_id(self):
        """Test 2.4: No knowledge retrieval without knowledge_base_id."""
        vector_search = StubVectorSearch()

        executor = NodeExecutor(
            prompt_service=StubPromptService(),
            vector_search=vector_search,
            llm_provider=StubLLMProvider(),
            embedding_provider=None,
        )

        node = SimpleNamespace(
            name="llm-node",
            configuration={},
        )

        fn = executor.build_node_function(node)
        state: AgentState = {
            "messages": [{"role": "user", "content": "hi"}],
            "current_response": "",
        }

        fn(state)

        assert not vector_search.search_called

    def test_node_function_skips_prompt_when_no_prompt_id(self):
        """Test 2.5: No prompt rendering without prompt_id."""
        prompt_svc = StubPromptService()

        executor = NodeExecutor(
            prompt_service=prompt_svc,
            vector_search=None,
            llm_provider=StubLLMProvider(),
            embedding_provider=None,
        )

        node = SimpleNamespace(
            name="llm-node",
            configuration={},
        )

        fn = executor.build_node_function(node)
        state: AgentState = {
            "messages": [{"role": "user", "content": "hi"}],
            "current_response": "",
        }

        fn(state)

        assert not prompt_svc.render_called

    def test_node_function_returns_updated_state(self):
        """Test 2.6: Returns state with assistant response."""
        executor = NodeExecutor(
            prompt_service=StubPromptService(),
            vector_search=None,
            llm_provider=StubLLMProvider(response="I can help"),
            embedding_provider=None,
        )

        node = SimpleNamespace(
            name="llm-node",
            configuration={},
        )

        fn = executor.build_node_function(node)
        state: AgentState = {
            "messages": [{"role": "user", "content": "help me"}],
            "current_response": "",
        }

        result = fn(state)

        assert result["current_response"] == "I can help"
        # Messages should include the new assistant response
        assistant_msgs = [m for m in result["messages"] if m["role"] == "assistant"]
        assert len(assistant_msgs) >= 1

    def test_node_function_propagates_llm_error(self):
        """Test 2.7: LLM provider errors propagate."""

        class ErrorLLM:
            def complete(self, messages, model=None, temperature=0.7):
                raise RuntimeError("LLM down")

        executor = NodeExecutor(
            prompt_service=StubPromptService(),
            vector_search=None,
            llm_provider=ErrorLLM(),
            embedding_provider=None,
        )

        node = SimpleNamespace(
            name="llm-node",
            configuration={},
        )

        fn = executor.build_node_function(node)
        state: AgentState = {
            "messages": [{"role": "user", "content": "hi"}],
            "current_response": "",
        }

        with pytest.raises(RuntimeError, match="LLM down"):
            fn(state)


class TestNodeExecutorPythonFunction:
    """Tests for NodeExecutor with execution_mode='python_function'."""

    def test_python_function_mode_calls_service(self):
        """Node with execution_mode=python_function calls PythonFunctionService."""
        import uuid

        fn_id = uuid.uuid4()
        expected_result: AgentState = {
            "messages": [
                {"role": "user", "content": "hi"},
                {"role": "assistant", "content": "from python"},
            ],
            "current_response": "from python",
        }
        fn_service = StubPythonFunctionService(result=expected_result)

        executor = NodeExecutor(
            prompt_service=StubPromptService(),
            vector_search=None,
            llm_provider=StubLLMProvider(),
            embedding_provider=None,
            python_function_service=fn_service,
        )

        node = SimpleNamespace(
            name="py-node",
            configuration={
                "execution_mode": "python_function",
                "python_function_id": str(fn_id),
            },
        )

        fn = executor.build_node_function(node)
        state: AgentState = {
            "messages": [{"role": "user", "content": "hi"}],
            "current_response": "",
        }

        result = fn(state)

        assert fn_service.execute_called
        assert result["current_response"] == "from python"

    def test_prompt_mode_unchanged_when_no_execution_mode(self):
        """Node without execution_mode defaults to prompt (backward compatible)."""
        llm = StubLLMProvider(response="llm response")

        executor = NodeExecutor(
            prompt_service=StubPromptService(),
            vector_search=None,
            llm_provider=llm,
            embedding_provider=None,
            python_function_service=StubPythonFunctionService(),
        )

        node = SimpleNamespace(
            name="llm-node",
            configuration={},
        )

        fn = executor.build_node_function(node)
        state: AgentState = {
            "messages": [{"role": "user", "content": "hi"}],
            "current_response": "",
        }

        result = fn(state)

        assert result["current_response"] == "llm response"

    def test_python_function_passthrough_when_no_service(self):
        """Node with python_function mode but no service passes state through."""
        executor = NodeExecutor(
            prompt_service=StubPromptService(),
            vector_search=None,
            llm_provider=StubLLMProvider(),
            embedding_provider=None,
        )

        node = SimpleNamespace(
            name="py-node",
            configuration={
                "execution_mode": "python_function",
                "python_function_id": "some-id",
            },
        )

        fn = executor.build_node_function(node)
        state: AgentState = {
            "messages": [{"role": "user", "content": "hi"}],
            "current_response": "",
        }

        result = fn(state)

        # Should pass through unchanged
        assert result == state

    def test_python_function_propagates_errors(self):
        """Runtime errors from python function propagate."""
        import uuid

        class ErrorFnService:
            def execute(self, function_id, state):
                raise RuntimeError("function crashed")

        executor = NodeExecutor(
            prompt_service=StubPromptService(),
            vector_search=None,
            llm_provider=StubLLMProvider(),
            embedding_provider=None,
            python_function_service=ErrorFnService(),
        )

        node = SimpleNamespace(
            name="py-node",
            configuration={
                "execution_mode": "python_function",
                "python_function_id": str(uuid.uuid4()),
            },
        )

        fn = executor.build_node_function(node)
        state: AgentState = {
            "messages": [{"role": "user", "content": "hi"}],
            "current_response": "",
        }

        with pytest.raises(RuntimeError, match="function crashed"):
            fn(state)
