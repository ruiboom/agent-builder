"""Tests for Pydantic schemas."""

import uuid
from datetime import UTC, datetime

import pytest
from pydantic import ValidationError
from scripts.api.schemas.agents import AgentCreate, AgentResponse
from scripts.api.schemas.chat import ChatMessageRequest, ChatSessionCreate
from scripts.api.schemas.execution import ExecuteRequest
from scripts.api.schemas.graphs import GraphResponse
from scripts.api.schemas.test_cases import GenerateRequest, TestCaseCreate
from scripts.api.schemas.test_runs import CompareRequest, TestRunCreate
from scripts.api.schemas.test_sets import TestSetCreate, TestSetResponse


class TestAgentSchemas:
    """Tests 11.1-11.3: Agent Pydantic schemas."""

    def test_agent_create_validates_required_fields(self):
        """Test 11.1: AgentCreate with valid name."""
        schema = AgentCreate(name="test-agent")
        assert schema.name == "test-agent"

    def test_agent_create_rejects_empty_name(self):
        """Test 11.2: AgentCreate rejects empty name."""
        with pytest.raises(ValidationError):
            AgentCreate(name="")

    def test_agent_response_serialises_from_attributes(self):
        """Test 11.3: AgentResponse from ORM-like dict."""
        now = datetime.now(UTC)
        data = {
            "id": uuid.uuid4(),
            "name": "test",
            "description": None,
            "status": "draft",
            "created_at": now,
            "updated_at": now,
        }
        schema = AgentResponse(**data)
        assert schema.name == "test"
        assert schema.id == data["id"]


class TestExecutionSchemas:
    """Tests 11.4-11.5: Execution Pydantic schemas."""

    def test_execute_request_validates_message(self):
        """Test 11.4: ExecuteRequest with valid message."""
        schema = ExecuteRequest(message="hello")
        assert schema.message == "hello"

    def test_execute_request_rejects_empty_message(self):
        """Test 11.5: ExecuteRequest rejects empty message."""
        with pytest.raises(ValidationError):
            ExecuteRequest(message="")


class TestGraphSchemas:
    """Test 11.6: Graph Pydantic schemas."""

    def test_graph_response_serialises(self):
        """Test 11.6: GraphResponse from attributes."""
        now = datetime.now(UTC)
        data = {
            "id": uuid.uuid4(),
            "name": "test-graph",
            "description": None,
            "agent_id": uuid.uuid4(),
            "created_at": now,
            "updated_at": now,
        }
        schema = GraphResponse(**data)
        assert schema.name == "test-graph"


class TestTestSetSchemas:
    """TestSet Pydantic schemas."""

    def test_test_set_create_validates_required_fields(self):
        schema = TestSetCreate(agent_id=uuid.uuid4(), name="my-set")
        assert schema.name == "my-set"

    def test_test_set_create_rejects_empty_name(self):
        with pytest.raises(ValidationError):
            TestSetCreate(agent_id=uuid.uuid4(), name="")

    def test_test_set_response_serialises_from_attributes(self):
        now = datetime.now(UTC)
        data = {
            "id": uuid.uuid4(),
            "agent_id": uuid.uuid4(),
            "name": "test-set",
            "description": None,
            "created_at": now,
            "updated_at": now,
        }
        schema = TestSetResponse(**data)
        assert schema.name == "test-set"


class TestTestCaseSchemas:
    """TestCase Pydantic schemas."""

    def test_test_case_create_validates_name_and_turns(self):
        schema = TestCaseCreate(
            name="case-1", turns=[{"role": "user", "content": "hi"}]
        )
        assert schema.name == "case-1"

    def test_generate_request_requires_personas(self):
        with pytest.raises(ValidationError):
            GenerateRequest(template="hello", personas=[])


class TestTestRunSchemas:
    """TestRun Pydantic schemas."""

    def test_test_run_create_validates_evaluator_names(self):
        schema = TestRunCreate(
            test_set_id=uuid.uuid4(),
            agent_id=uuid.uuid4(),
            evaluator_names=["exact_match"],
        )
        assert schema.evaluator_names == ["exact_match"]

    def test_test_run_create_rejects_empty_evaluator_names(self):
        with pytest.raises(ValidationError):
            TestRunCreate(
                test_set_id=uuid.uuid4(),
                agent_id=uuid.uuid4(),
                evaluator_names=[],
            )

    def test_compare_request_validates_uuids(self):
        schema = CompareRequest(
            baseline_run_id=uuid.uuid4(),
            current_run_id=uuid.uuid4(),
        )
        assert schema.thresholds is None


class TestChatSchemas:
    """Chat Pydantic schemas."""

    def test_chat_session_create_validates_agent_id(self):
        agent_id = uuid.uuid4()
        schema = ChatSessionCreate(agent_id=agent_id)
        assert schema.agent_id == agent_id

    def test_chat_message_request_rejects_empty_message(self):
        with pytest.raises(ValidationError):
            ChatMessageRequest(message="")
