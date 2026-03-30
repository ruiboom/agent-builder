"""Node executor — builds real node functions for compiled graphs."""

from typing import Any
from uuid import UUID

from scripts.core.agent.types import AgentState


class NodeExecutor:
    """Builds executable node functions for prompt-based or Python function nodes."""

    def __init__(
        self,
        prompt_service: Any,
        vector_search: Any,
        llm_provider: Any,
        embedding_provider: Any,
        python_function_service: Any = None,
    ) -> None:
        self._prompt_service = prompt_service
        self._vector_search = vector_search
        self._llm_provider = llm_provider
        self._embedding_provider = embedding_provider
        self._python_function_service = python_function_service

    def build_node_function(self, node: Any) -> Any:
        """Build a callable node function for a graph node."""
        config = getattr(node, "configuration", {}) or {}
        execution_mode = config.get("execution_mode", "prompt")

        if execution_mode == "python_function":
            return self._build_python_function_node(config)
        return self._build_prompt_node(config)

    def _build_prompt_node(self, config: dict[str, Any]) -> Any:
        """Build a node function that renders a prompt and calls the LLM."""
        prompt_id = config.get("prompt_id")
        knowledge_base_id = config.get("knowledge_base_id")

        prompt_service = self._prompt_service
        vector_search = self._vector_search
        llm_provider = self._llm_provider
        embedding_provider = self._embedding_provider

        def _node_fn(state: AgentState) -> AgentState:
            messages: list[dict[str, str]] = list(state["messages"])

            # Render prompt if configured
            system_content = None
            if prompt_id and prompt_service:
                rendered = prompt_service.render(UUID(prompt_id), variables={})
                system_content = rendered

            # Retrieve knowledge if configured
            if knowledge_base_id and vector_search and embedding_provider:
                last_user_msg = ""
                for m in reversed(messages):
                    if m["role"] == "user":
                        last_user_msg = m["content"]
                        break
                query_embedding = embedding_provider.embed([last_user_msg])[0]
                chunks = vector_search.search(
                    query_embedding=query_embedding,
                    knowledge_base_id=UUID(knowledge_base_id),
                )
                if chunks:
                    context = "\n".join(c.content for c in chunks)
                    if system_content:
                        system_content += f"\n\nContext:\n{context}"
                    else:
                        system_content = f"Context:\n{context}"

            # Build LLM messages
            llm_messages: list[dict[str, str]] = []
            if system_content:
                llm_messages.append({"role": "system", "content": system_content})
            llm_messages.extend(messages)

            # Call LLM
            response = llm_provider.complete(messages=llm_messages)

            # Build updated state
            updated_messages = list(messages)
            updated_messages.append({"role": "assistant", "content": response})

            return {
                "messages": updated_messages,
                "current_response": response,
            }

        return _node_fn

    def _build_python_function_node(self, config: dict[str, Any]) -> Any:
        """Build a node function that executes a stored Python function."""
        python_function_id = config.get("python_function_id")
        python_function_service = self._python_function_service

        def _node_fn(state: AgentState) -> AgentState:
            if not python_function_id or not python_function_service:
                return state
            result: AgentState = python_function_service.execute(
                UUID(python_function_id), state
            )
            return result

        return _node_fn
