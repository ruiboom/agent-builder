"""Agent execution types."""

from typing import TypedDict


class AgentState(TypedDict):
    """State flowing through a LangGraph agent execution."""

    messages: list[dict[str, str]]
    current_response: str
