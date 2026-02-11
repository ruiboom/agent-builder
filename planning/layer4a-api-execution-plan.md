# Layer 4a: API + Real Execution Core — Planning Document

**Design doc**: `/planning/layer4a-api-execution-design.md`
**Status**: In Review

---

## Progress

- Phase 0: Design approved, plan under review

---

## 1. Objective

See layer4a-api-execution-design.md Section 1 (Problem Statement) and Section 2.1 (Goals).

Summary: Expose all existing services through a FastAPI REST API, implement an LLM provider abstraction with LiteLLM, replace graph placeholder nodes with real execution (prompt + knowledge + LLM), and create a `GraphAgent` implementing the `ConversationAgent` protocol.

---

## 2. Scope

See layer4a-api-execution-design.md Section 2 (Goals & Non-Goals) for complete scope definition.

In Scope Summary:
- FastAPI app scaffold with lifespan, router registration, and exception handlers
- Dependency injection via FastAPI `Depends()` — session-per-request, repos, services
- Pydantic request/response schemas for all domains (agents, graphs, nodes, edges, knowledge, documents, prompts)
- CRUD endpoints for agents, graphs, nodes, edges, knowledge bases, documents, prompts
- Action endpoints: validate graph, compile graph, ingest document, activate/rollback/render prompt
- Agent execution endpoint: send message, get response
- `LLMProvider` protocol with `LiteLLMProvider` implementation
- `NodeExecutor` — builds real node functions (prompt + knowledge + LLM)
- `GraphAgent` — `ConversationAgent` implementation wrapping compiled LangGraph graphs
- Exception-to-HTTP mapping (domain exceptions → HTTP status codes)

Out of Scope Summary:
- Testing API endpoints (Layer 4b)
- Manual chat endpoint / WebSocket / SSE (Layer 4b)
- State persistence / checkpointer (Layer 4b)
- React frontend (Layer 4c)
- Authentication (not needed — local tool)
- Streaming responses (deferred)
- Async execution (project is synchronous)

---

## 3. Test Strategy Overview

### High-Level Test Areas

Layer 4a adds two categories of code: an API layer and an agent execution module. API endpoints are tested via FastAPI `TestClient` with dependency overrides (no real database, no real LLM). Agent execution classes are tested with stub dependencies following the same patterns as Layers 2–3.

No new integration tests needed — API tests use `TestClient` with stubs, and agent execution tests use stub LLM providers. The existing integration tests for repositories and vector search remain unchanged.

### Module 1: LLMProvider and LiteLLMProvider (`scripts/core/agent/llm.py`)

**Unit tests (mock litellm):**

Test 1.1: LiteLLMProvider.complete calls litellm.completion with correct parameters
- Setup: Mock `litellm.completion` to return a canned response, call `complete(messages=[{"role": "user", "content": "hello"}])`
- Expected: `litellm.completion` called with model, messages, and temperature

Test 1.2: LiteLLMProvider.complete extracts response text from litellm response
- Setup: Mock `litellm.completion` returning `{"choices": [{"message": {"content": "hi"}}]}`
- Expected: Returns "hi"

Test 1.3: LiteLLMProvider.complete uses default model from constructor
- Setup: Provider created with `model="gpt-4o"`, call `complete(messages=...)`
- Expected: `litellm.completion` called with `model="gpt-4o"`

Test 1.4: LiteLLMProvider.complete allows model override per call
- Setup: Provider created with `model="gpt-4o"`, call `complete(messages=..., model="claude-sonnet-4-5-20250929")`
- Expected: `litellm.completion` called with `model="claude-sonnet-4-5-20250929"`

Test 1.5: LiteLLMProvider.complete passes temperature parameter
- Setup: Call `complete(messages=..., temperature=0.0)`
- Expected: `litellm.completion` called with `temperature=0.0`

Test 1.6: LiteLLMProvider.complete raises on litellm error
- Setup: Mock `litellm.completion` raising an exception
- Expected: Exception propagates

Test 1.7: LLMProvider protocol is runtime-checkable
- Setup: Check `isinstance(LiteLLMProvider("model"), LLMProvider)`
- Expected: True

### Module 2: NodeExecutor (`scripts/core/agent/executor.py`)

**Unit tests (stub prompt service, stub vector search, stub LLM provider):**

Test 2.1: Creates a node function that calls LLM with rendered prompt
- Setup: Node with prompt_id in configuration, stub prompt service renders "You are a bot", stub LLM returns "hello"
- Expected: Node function calls LLM with system prompt "You are a bot" and user message

Test 2.2: Node function includes conversation history in LLM call
- Setup: State with messages=[{"role": "user", "content": "hi"}, {"role": "assistant", "content": "hey"}], new user message
- Expected: LLM called with full message history

Test 2.3: Node function retrieves knowledge context when knowledge_base_id configured
- Setup: Node with knowledge_base_id in configuration, stub vector search returns chunks
- Expected: Knowledge context included in system prompt or messages

Test 2.4: Node function skips knowledge retrieval when no knowledge_base_id
- Setup: Node with no knowledge_base_id
- Expected: Vector search not called, LLM called without knowledge context

Test 2.5: Node function skips prompt rendering when no prompt_id configured
- Setup: Node with no prompt_id in configuration
- Expected: Prompt service not called, LLM called with just conversation messages

Test 2.6: Node function returns updated state with assistant response
- Setup: LLM returns "I can help"
- Expected: Returned state has updated messages list and current_response="I can help"

Test 2.7: Node function handles LLM provider error
- Setup: Stub LLM raises RuntimeError
- Expected: Error propagates (not swallowed)

### Module 3: GraphAgent (`scripts/core/agent/agent.py`)

**Unit tests (stub compiler, stub node executor, stub LLM):**

Test 3.1: GraphAgent implements ConversationAgent protocol
- Setup: `isinstance(GraphAgent(...), ConversationAgent)`
- Expected: True

Test 3.2: GraphAgent.send appends user message and returns response
- Setup: Graph with single node, stub LLM returns "hello"
- Expected: send("hi") returns "hello"

Test 3.3: GraphAgent.send maintains conversation history across calls
- Setup: Call send("hi"), then send("how are you")
- Expected: Second call includes both previous messages in history

Test 3.4: GraphAgent.reset clears conversation history
- Setup: Call send("hi"), then reset(), then send("hello")
- Expected: Second send has no prior history

Test 3.5: GraphAgent.send invokes compiled graph execution
- Setup: Mock the compiled graph's invoke method
- Expected: Graph invoked with state containing messages

Test 3.6: GraphAgent works with multi-node graph
- Setup: Graph with entry→A→B→exit, stub LLM
- Expected: send() returns final node's output

Test 3.7: GraphAgent raises when agent has no graph
- Setup: Agent with no associated graph
- Expected: Raises ValueError

### Module 4: FastAPI App and Exception Handlers (`scripts/api/main.py`, `scripts/api/exceptions.py`)

**Unit tests (TestClient):**

Test 4.1: App starts and serves root endpoint
- Setup: TestClient with app
- Expected: GET `/api/health` returns 200 with `{"status": "ok"}`

Test 4.2: EntityNotFoundError maps to 404
- Setup: Endpoint that raises EntityNotFoundError
- Expected: 404 response with `{"detail": "...", "error_type": "not_found"}`

Test 4.3: DuplicateEntityError maps to 409
- Setup: Endpoint that raises DuplicateEntityError
- Expected: 409 response with `{"detail": "...", "error_type": "duplicate"}`

Test 4.4: ForeignKeyViolationError maps to 409
- Setup: Endpoint that raises ForeignKeyViolationError
- Expected: 409 response with `{"detail": "...", "error_type": "foreign_key"}`

Test 4.5: GraphNotValidatedError maps to 422
- Setup: Endpoint that raises GraphNotValidatedError
- Expected: 422 response with `{"detail": "..."}`

Test 4.6: Unhandled exceptions return 500
- Setup: Endpoint that raises RuntimeError
- Expected: 500 response with generic error message

### Module 5: Agent CRUD Router (`scripts/api/routers/agents.py`)

**Unit tests (TestClient with stub repo):**

Test 5.1: POST /api/agents creates agent and returns 201
- Setup: `{"name": "my-agent", "description": "A test agent"}`
- Expected: 201 with agent response including id, name, timestamps

Test 5.2: GET /api/agents returns paginated list
- Setup: 3 agents in stub repo
- Expected: 200 with `{"items": [...], "total": 3}`

Test 5.3: GET /api/agents with pagination params
- Setup: 5 agents, `?limit=2&offset=1`
- Expected: 200 with 2 items

Test 5.4: GET /api/agents/{id} returns agent detail
- Setup: Agent with known ID
- Expected: 200 with agent response

Test 5.5: GET /api/agents/{id} returns 404 for missing agent
- Setup: Random UUID
- Expected: 404

Test 5.6: PUT /api/agents/{id} updates agent
- Setup: Agent with known ID, `{"name": "updated"}`
- Expected: 200 with updated name

Test 5.7: DELETE /api/agents/{id} soft-deletes agent
- Setup: Agent with known ID
- Expected: 200, agent marked as deleted

Test 5.8: POST /api/agents rejects duplicate name
- Setup: Agent "my-agent" already exists
- Expected: 409

### Module 6: Graph CRUD + Actions Router (`scripts/api/routers/graphs.py`)

**Unit tests (TestClient with stub repo, stub validator, stub compiler):**

Test 6.1: POST /api/graphs creates graph and returns 201
- Setup: `{"name": "main-graph", "agent_id": "..."}`
- Expected: 201 with graph response

Test 6.2: GET /api/graphs/{id} returns graph detail
- Setup: Graph with known ID
- Expected: 200 with graph response

Test 6.3: POST /api/graphs/{id}/validate returns validation result
- Setup: Stub validator returns valid result
- Expected: 200 with `{"is_valid": true, "errors": []}`

Test 6.4: POST /api/graphs/{id}/validate returns validation errors
- Setup: Stub validator returns invalid result with errors
- Expected: 200 with `{"is_valid": false, "errors": [{"error_type": "missing_entry", ...}]}`

Test 6.5: POST /api/graphs/{id}/compile returns success on valid graph
- Setup: Stub validator returns valid, stub compiler compiles
- Expected: 200 with `{"status": "compiled"}`

Test 6.6: POST /api/graphs/{id}/compile returns 422 on invalid graph
- Setup: Stub compiler raises GraphNotValidatedError
- Expected: 422

### Module 7: Node and Edge CRUD Routers (`scripts/api/routers/nodes.py`, `scripts/api/routers/edges.py`)

**Unit tests (TestClient with stub repos):**

Test 7.1: POST /api/graphs/{graph_id}/nodes creates node
- Setup: `{"name": "llm-node", "node_type": "entry", "configuration": {}}`
- Expected: 201 with node response

Test 7.2: GET /api/graphs/{graph_id}/nodes lists nodes for graph
- Setup: 3 nodes for graph
- Expected: 200 with list of nodes

Test 7.3: PUT /api/nodes/{id} updates node
- Setup: Existing node, `{"name": "updated-node"}`
- Expected: 200 with updated fields

Test 7.4: DELETE /api/nodes/{id} soft-deletes node
- Expected: 200

Test 7.5: POST /api/graphs/{graph_id}/edges creates edge
- Setup: `{"source_node_id": "...", "target_node_id": "...", "edge_type": "unconditional"}`
- Expected: 201 with edge response

Test 7.6: GET /api/graphs/{graph_id}/edges lists edges for graph
- Expected: 200 with list of edges

Test 7.7: DELETE /api/edges/{id} soft-deletes edge
- Expected: 200

### Module 8: Knowledge + Document Router (`scripts/api/routers/knowledge.py`)

**Unit tests (TestClient with stub repos, stub pipeline):**

Test 8.1: POST /api/knowledge-bases creates knowledge base
- Setup: `{"name": "docs-kb", "agent_id": "..."}`
- Expected: 201

Test 8.2: GET /api/knowledge-bases/{id} returns knowledge base detail
- Expected: 200

Test 8.3: POST /api/knowledge-bases/{kb_id}/documents creates document
- Setup: `{"name": "guide.md", "source": "/path/guide.md"}`
- Expected: 201 with status="pending"

Test 8.4: POST /api/documents/{id}/ingest triggers pipeline
- Setup: Stub pipeline ingest succeeds
- Expected: 200 with `{"status": "processing"}`

Test 8.5: POST /api/documents/{id}/ingest returns 404 for missing document
- Setup: Random UUID
- Expected: 404

### Module 9: Prompt Router (`scripts/api/routers/prompts.py`)

**Unit tests (TestClient with stub repo, stub service):**

Test 9.1: POST /api/prompts creates prompt version
- Setup: `{"agent_id": "...", "name": "system", "content": "You are {{role}}", "variables": ["role"]}`
- Expected: 201 with version=1

Test 9.2: GET /api/prompts/{id} returns prompt detail
- Expected: 200

Test 9.3: POST /api/prompts/{id}/activate activates version
- Setup: Stub service activates successfully
- Expected: 200 with is_active=true

Test 9.4: POST /api/prompts/rollback rolls back to version
- Setup: `{"agent_id": "...", "name": "system", "version": 1}`
- Expected: 200 with version=1, is_active=true

Test 9.5: POST /api/prompts/{id}/render renders template
- Setup: `{"variables": {"role": "assistant"}}`, stub service returns "You are assistant"
- Expected: 200 with `{"rendered": "You are assistant"}`

Test 9.6: POST /api/prompts/{id}/render returns 422 for undefined variable
- Setup: Stub service raises jinja2.UndefinedError
- Expected: 422

### Module 10: Execution Router (`scripts/api/routers/execution.py`)

**Unit tests (TestClient with stub GraphAgent):**

Test 10.1: POST /api/agents/{id}/execute returns agent response
- Setup: `{"message": "Hello"}`, stub GraphAgent.send returns "Hi there"
- Expected: 200 with `{"response": "Hi there"}`

Test 10.2: POST /api/agents/{id}/execute returns 404 for missing agent
- Setup: Random UUID
- Expected: 404

Test 10.3: POST /api/agents/{id}/execute returns 422 when agent has no graph
- Setup: Agent exists but has no compiled graph
- Expected: 422

Test 10.4: POST /api/agents/{id}/execute returns 502 on LLM provider error
- Setup: Stub GraphAgent.send raises LLM error
- Expected: 502

### Module 11: Pydantic Schemas (`scripts/api/schemas/`)

**Unit tests (no dependencies):**

Test 11.1: AgentCreate validates required fields
- Setup: `AgentCreate(name="test")`
- Expected: Valid

Test 11.2: AgentCreate rejects empty name
- Setup: `AgentCreate(name="")`
- Expected: ValidationError

Test 11.3: AgentResponse serialises from ORM model attributes
- Setup: Dict with id, name, description, status, created_at, updated_at
- Expected: Valid AgentResponse with correct fields

Test 11.4: ExecuteRequest validates required message field
- Setup: `ExecuteRequest(message="hello")`
- Expected: Valid

Test 11.5: ExecuteRequest rejects empty message
- Setup: `ExecuteRequest(message="")`
- Expected: ValidationError

Test 11.6: GraphResponse includes node and edge counts (if applicable)
- Setup: Dict with graph fields
- Expected: Valid GraphResponse

### Module 12: Dependencies (`scripts/api/dependencies.py`)

**Unit tests:**

Test 12.1: get_session yields a SQLAlchemy session and closes it
- Setup: Mock engine and session factory
- Expected: Session yielded and closed after use

Test 12.2: get_agent_repo returns AgentRepository with injected session
- Setup: Mock session
- Expected: AgentRepository instance with correct session

Test 12.3: get_prompt_service returns PromptService with injected repo
- Setup: Mock PromptRepository
- Expected: PromptService instance

---

**Test execution order (dependency chain):**

1. Pydantic schemas (pure data classes, no dependencies)
2. LLMProvider + LiteLLMProvider (mock litellm, no service dependencies)
3. NodeExecutor (stub LLM, stub prompt, stub vector search)
4. GraphAgent (stub compiler, stub executor)
5. Exception handlers (isolated TestClient tests)
6. Dependencies (mock session/repo factories)
7. Agent CRUD router (TestClient + stub repos)
8. Graph CRUD + actions router (TestClient + stub validator/compiler)
9. Node/Edge routers (TestClient + stub repos)
10. Knowledge/Document router (TestClient + stub repos/pipeline)
11. Prompt router (TestClient + stub service)
12. Execution router (TestClient + stub GraphAgent)

---

## 4. Implementation Approach

### 4.0 Decision References

| Decision | Category | Choice | Constraint | Reversibility |
| -------- | -------- | ------ | ---------- | ------------- |
| API framework | Architectural | FastAPI with sync endpoints | All endpoint functions `def`, not `async def` | Simple rollback |
| LLM provider | Integration | LiteLLM behind `LLMProvider` protocol | Protocol must be runtime-checkable | Simple rollback |
| Node execution | Architectural | Node functions resolve prompt + knowledge + LLM | Node functions injectable with services | Moderate |
| Dependency injection | Architectural | FastAPI `Depends()` with session-per-request | Session lifecycle managed by dependency | Simple rollback |
| Serialisation | Data | Separate Pydantic schemas from ORM models | One schema module per domain | Simple rollback |

> Extracted from design document Section 3.2 Decision Cards.

### 4.1 API Layer Pattern

All API routers follow the same pattern:
- Router created with `APIRouter(prefix="/api/...", tags=["..."])`
- Endpoints receive dependencies via `Depends()` — repos, services, session
- Endpoints call repository/service methods and convert results to Pydantic response models
- No business logic in endpoints — all logic delegated to services or repositories
- Exception handlers registered on the app, not per-router

### 4.2 Agent Module — LLMProvider (`scripts/core/agent/llm.py`)

**LLMProvider protocol:**
```python
@runtime_checkable
class LLMProvider(Protocol):
    def complete(
        self,
        messages: list[dict[str, str]],
        model: str | None = None,
        temperature: float = 0.7,
    ) -> str: ...
```

**LiteLLMProvider:**
- Constructor: `__init__(self, model: str, temperature: float = 0.7)`
- `complete(messages, model=None, temperature=None) -> str`:
  1. Calls `litellm.completion(model=model or self._model, messages=messages, temperature=temperature or self._temperature)`
  2. Extracts `response.choices[0].message.content`
  3. Returns the text string

### 4.3 Agent Module — NodeExecutor (`scripts/core/agent/executor.py`)

- Constructor: `__init__(self, prompt_service: PromptService, vector_search: VectorSearch | None, llm_provider: LLMProvider, embedding_provider: EmbeddingProvider | None)`
- `build_node_function(node: Any) -> Callable`:
  1. Reads `prompt_id` from `node.configuration.get("prompt_id")`
  2. Reads `knowledge_base_id` from `node.configuration.get("knowledge_base_id")`
  3. Returns a closure that, when called with `AgentState`:
     a. Optionally renders prompt via `prompt_service.render(prompt_id, variables)` — includes conversation context
     b. Optionally retrieves knowledge chunks via `vector_search.search(query_embedding, kb_id)` using `embedding_provider.embed()` on the latest user message
     c. Builds message list: system prompt (rendered prompt + knowledge context) + conversation history
     d. Calls `llm_provider.complete(messages)`
     e. Returns updated `AgentState` with new assistant message and `current_response`

### 4.4 Agent Module — GraphAgent (`scripts/core/agent/agent.py`)

- Constructor: `__init__(self, compiled_graph: CompiledGraph, initial_state: AgentState | None = None)`
- `send(message: str) -> str`:
  1. Appends `{"role": "user", "content": message}` to `self._messages`
  2. Builds `AgentState(messages=self._messages, current_response="")`
  3. Invokes compiled graph with state
  4. Extracts `current_response` from final state
  5. Appends `{"role": "assistant", "content": response}` to `self._messages`
  6. Returns response
- `reset() -> None`:
  1. Clears `self._messages` list

**AgentState:**
```python
class AgentState(TypedDict):
    messages: list[dict[str, str]]
    current_response: str
```

### 4.5 API — App and Exception Handlers (`scripts/api/main.py`, `scripts/api/exceptions.py`)

**main.py:**
- Creates FastAPI app with title, version, and lifespan
- Registers all routers from `scripts/api/routers/`
- Registers exception handlers from `scripts/api/exceptions.py`
- Health check endpoint: `GET /api/health` → `{"status": "ok"}`

**exceptions.py:**
- Maps domain exceptions to HTTP responses:
  - `EntityNotFoundError` → 404 `{"detail": message, "error_type": "not_found"}`
  - `DuplicateEntityError` → 409 `{"detail": message, "error_type": "duplicate"}`
  - `ForeignKeyViolationError` → 409 `{"detail": message, "error_type": "foreign_key"}`
  - `GraphNotValidatedError` → 422 `{"detail": message}`
  - `jinja2.UndefinedError` → 422 `{"detail": message}`
  - Generic `Exception` → 500 `{"detail": "Internal server error"}`

### 4.6 API — Dependencies (`scripts/api/dependencies.py`)

Session-per-request pattern via FastAPI generators:

```python
def get_session() -> Generator[Session, None, None]:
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

def get_agent_repo(session: Session = Depends(get_session)) -> AgentRepository:
    return AgentRepository(session)

def get_graph_validator(graph_repo: GraphRepository = Depends(get_graph_repo)) -> GraphValidator:
    return GraphValidator(graph_repo)

# ... similar for all repos and services
```

### 4.7 API — Pydantic Schemas (`scripts/api/schemas/`)

One schema file per domain:

**agents.py:** `AgentCreate`, `AgentUpdate`, `AgentResponse`, `AgentListResponse`
**graphs.py:** `GraphCreate`, `GraphUpdate`, `GraphResponse`, `ValidationResultResponse`, `ValidationErrorResponse`
**nodes.py:** `NodeCreate`, `NodeUpdate`, `NodeResponse`
**edges.py:** `EdgeCreate`, `EdgeUpdate`, `EdgeResponse`
**knowledge.py:** `KnowledgeBaseCreate`, `KnowledgeBaseResponse`, `DocumentCreate`, `DocumentResponse`
**prompts.py:** `PromptCreate`, `PromptResponse`, `PromptRenderRequest`, `PromptRenderResponse`, `PromptRollbackRequest`
**execution.py:** `ExecuteRequest`, `ExecuteResponse`

All response schemas use `model_config = ConfigDict(from_attributes=True)` for ORM compatibility.

### 4.8 API — Routers

**agents.py (`/api/agents`):**
- `POST /` → create agent
- `GET /` → list agents (query params: `limit`, `offset`)
- `GET /{id}` → get agent by ID
- `PUT /{id}` → update agent
- `DELETE /{id}` → soft-delete agent

**graphs.py (`/api/graphs`):**
- `POST /` → create graph
- `GET /{id}` → get graph by ID
- `PUT /{id}` → update graph
- `DELETE /{id}` → soft-delete graph
- `POST /{id}/validate` → validate graph structure
- `POST /{id}/compile` → compile graph (validates first)

**nodes.py (`/api/graphs/{graph_id}/nodes`):**
- `POST /` → create node in graph
- `GET /` → list nodes for graph

**nodes.py (`/api/nodes`):**
- `PUT /{id}` → update node
- `DELETE /{id}` → soft-delete node

**edges.py (`/api/graphs/{graph_id}/edges`):**
- `POST /` → create edge in graph
- `GET /` → list edges for graph

**edges.py (`/api/edges`):**
- `DELETE /{id}` → soft-delete edge

**knowledge.py (`/api/knowledge-bases`):**
- `POST /` → create knowledge base
- `GET /{id}` → get knowledge base
- `GET /` → list knowledge bases

**knowledge.py (`/api/documents`):**
- `POST /api/knowledge-bases/{kb_id}/documents` → create document
- `POST /api/documents/{id}/ingest` → trigger ingestion pipeline

**prompts.py (`/api/prompts`):**
- `POST /` → create prompt version
- `GET /{id}` → get prompt
- `POST /{id}/activate` → activate version
- `POST /rollback` → rollback to version
- `POST /{id}/render` → render template

**execution.py (`/api/agents/{id}/execute`):**
- `POST /` → send message to agent, get response

### 4.9 GraphCompiler Modification

The only change to existing Layer 2 code. `GraphCompiler.compile()` accepts an optional `node_executor` parameter:

- When `node_executor` is `None` (default): uses `_make_placeholder()` — backwards compatible
- When `node_executor` is provided: uses `node_executor.build_node_function(node)` for each non-entry/exit node

This keeps existing compiler tests passing while enabling real execution.

---

## 5. Files Affected

### New Files

**Agent execution module:**
- `scripts/core/agent/__init__.py` — Agent module init (exports LLMProvider, LiteLLMProvider, NodeExecutor, GraphAgent, AgentState)
- `scripts/core/agent/llm.py` — LLMProvider protocol and LiteLLMProvider class
- `scripts/core/agent/executor.py` — NodeExecutor class with build_node_function()
- `scripts/core/agent/agent.py` — GraphAgent class implementing ConversationAgent
- `scripts/core/agent/types.py` — AgentState TypedDict

**API layer:**
- `scripts/api/__init__.py` — API package init
- `scripts/api/main.py` — FastAPI app creation, router registration, health endpoint
- `scripts/api/exceptions.py` — Exception-to-HTTP-response handlers
- `scripts/api/dependencies.py` — FastAPI dependency functions (session, repos, services)
- `scripts/api/schemas/__init__.py` — Schemas package init
- `scripts/api/schemas/agents.py` — Agent Pydantic schemas
- `scripts/api/schemas/graphs.py` — Graph + validation Pydantic schemas
- `scripts/api/schemas/nodes.py` — Node Pydantic schemas
- `scripts/api/schemas/edges.py` — Edge Pydantic schemas
- `scripts/api/schemas/knowledge.py` — KnowledgeBase + Document Pydantic schemas
- `scripts/api/schemas/prompts.py` — Prompt Pydantic schemas
- `scripts/api/schemas/execution.py` — Execution request/response schemas
- `scripts/api/routers/__init__.py` — Routers package init
- `scripts/api/routers/agents.py` — Agent CRUD endpoints
- `scripts/api/routers/graphs.py` — Graph CRUD + validate + compile endpoints
- `scripts/api/routers/nodes.py` — Node CRUD endpoints
- `scripts/api/routers/edges.py` — Edge CRUD endpoints
- `scripts/api/routers/knowledge.py` — KnowledgeBase + Document + ingest endpoints
- `scripts/api/routers/prompts.py` — Prompt CRUD + activate + rollback + render endpoints
- `scripts/api/routers/execution.py` — Agent execution endpoint

**Tests:**
- `tests/unit/core/test_llm_provider.py` — LLMProvider + LiteLLMProvider tests (1.1–1.7)
- `tests/unit/core/test_node_executor.py` — NodeExecutor tests (2.1–2.7)
- `tests/unit/core/test_graph_agent.py` — GraphAgent tests (3.1–3.7)
- `tests/unit/api/__init__.py` — API tests package init
- `tests/unit/api/test_main.py` — App + exception handler tests (4.1–4.6)
- `tests/unit/api/test_agents.py` — Agent router tests (5.1–5.8)
- `tests/unit/api/test_graphs.py` — Graph router tests (6.1–6.6)
- `tests/unit/api/test_nodes_edges.py` — Node + Edge router tests (7.1–7.7)
- `tests/unit/api/test_knowledge.py` — Knowledge + Document router tests (8.1–8.5)
- `tests/unit/api/test_prompts.py` — Prompt router tests (9.1–9.6)
- `tests/unit/api/test_execution.py` — Execution router tests (10.1–10.4)
- `tests/unit/api/test_schemas.py` — Schema validation tests (11.1–11.6)
- `tests/unit/api/test_dependencies.py` — Dependency function tests (12.1–12.3)

### Modified Files

- `scripts/core/graph/compiler.py` — Add optional `node_executor` parameter to `compile()` method
- `pyproject.toml` — Add `fastapi`, `uvicorn`, `litellm` to dependencies; add `httpx` to dev dependencies
- `tests/unit/core/stubs.py` — Add `StubLLMProvider`, `StubNodeExecutor` stubs

---

## 6. Dependencies

### Python Packages

- `fastapi` — HTTP framework, routing, dependency injection, OpenAPI docs
- `uvicorn` — ASGI server to run FastAPI application
- `litellm` — Unified LLM provider interface (OpenAI, Anthropic, Google, etc.)
- `httpx` (dev) — FastAPI TestClient requirement for API testing
- All Layer 1–3 dependencies unchanged

### Environment Variables

- `DATABASE_URL` — PostgreSQL connection string (existing)
- `LITELLM_MODEL` — Default LLM model name (e.g., `gpt-4o`, `claude-sonnet-4-5-20250929`). Required for real execution.
- Provider-specific API keys (e.g., `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`). Required for real execution, not for tests.

### External Services

- LLM provider (OpenAI, Anthropic, etc.) — called by `LiteLLMProvider` during real agent execution. Not called during tests (stubbed).

---

## 7. Execution Plan

```
Phase 1: Test Manifest     → Human approval required
Phase 2: Red State         → Human review required
Phase 3: Green State       → Human review required
Phase 4: Refactor          → Human decision required
Phase 5: Documentation     → Human sign-off required
```

**Invocation:** "Run Phase [N]" or "Execute Phase [N]: [Name]"

---

## 8. Type Definitions

```python
# scripts/core/agent/types.py

class AgentState(TypedDict):
    messages: list[dict[str, str]]
    current_response: str


# scripts/core/agent/llm.py

@runtime_checkable
class LLMProvider(Protocol):
    def complete(
        self,
        messages: list[dict[str, str]],
        model: str | None = None,
        temperature: float = 0.7,
    ) -> str: ...


# scripts/api/schemas/agents.py (representative)

class AgentCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: str | None = Field(None, max_length=1000)

class AgentUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = Field(None, max_length=1000)
    status: str | None = Field(None, max_length=50)

class AgentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str
    description: str | None
    status: str
    created_at: datetime
    updated_at: datetime

class AgentListResponse(BaseModel):
    items: list[AgentResponse]
    total: int


# scripts/api/schemas/execution.py

class ExecuteRequest(BaseModel):
    message: str = Field(..., min_length=1)

class ExecuteResponse(BaseModel):
    response: str
```

---

## 9. API Contracts

### Agent Endpoints

```
POST   /api/agents                    → 201 AgentResponse
GET    /api/agents                    → 200 AgentListResponse
GET    /api/agents/{id}               → 200 AgentResponse | 404
PUT    /api/agents/{id}               → 200 AgentResponse | 404
DELETE /api/agents/{id}               → 200 AgentResponse | 404
```

### Graph Endpoints

```
POST   /api/graphs                    → 201 GraphResponse
GET    /api/graphs/{id}               → 200 GraphResponse | 404
PUT    /api/graphs/{id}               → 200 GraphResponse | 404
DELETE /api/graphs/{id}               → 200 GraphResponse | 404
POST   /api/graphs/{id}/validate      → 200 ValidationResultResponse
POST   /api/graphs/{id}/compile       → 200 {"status": "compiled"} | 422
```

### Node Endpoints

```
POST   /api/graphs/{graph_id}/nodes   → 201 NodeResponse
GET    /api/graphs/{graph_id}/nodes   → 200 list[NodeResponse]
PUT    /api/nodes/{id}                → 200 NodeResponse | 404
DELETE /api/nodes/{id}                → 200 NodeResponse | 404
```

### Edge Endpoints

```
POST   /api/graphs/{graph_id}/edges   → 201 EdgeResponse
GET    /api/graphs/{graph_id}/edges   → 200 list[EdgeResponse]
DELETE /api/edges/{id}                → 200 EdgeResponse | 404
```

### Knowledge Endpoints

```
POST   /api/knowledge-bases                     → 201 KnowledgeBaseResponse
GET    /api/knowledge-bases/{id}                → 200 KnowledgeBaseResponse | 404
GET    /api/knowledge-bases                     → 200 list[KnowledgeBaseResponse]
POST   /api/knowledge-bases/{kb_id}/documents   → 201 DocumentResponse
POST   /api/documents/{id}/ingest               → 200 {"status": "processing"} | 404
```

### Prompt Endpoints

```
POST   /api/prompts                   → 201 PromptResponse
GET    /api/prompts/{id}              → 200 PromptResponse | 404
POST   /api/prompts/{id}/activate     → 200 PromptResponse
POST   /api/prompts/rollback          → 200 PromptResponse | 404
POST   /api/prompts/{id}/render       → 200 PromptRenderResponse | 422
```

### Execution Endpoints

```
POST   /api/agents/{id}/execute       → 200 ExecuteResponse | 404 | 422 | 502
```

### Health Endpoint

```
GET    /api/health                    → 200 {"status": "ok"}
```

### Error Response Format

All error responses follow:
```json
{
    "detail": "Human-readable error message",
    "error_type": "not_found | duplicate | foreign_key"
}
```

---

## Completion Criteria

- [ ] All in-scope behaviours implemented: FastAPI app, all routers, all schemas, exception handlers, dependencies, LLMProvider, LiteLLMProvider, NodeExecutor, GraphAgent, AgentState, GraphCompiler modification
- [ ] All 76 test scenarios passing (tests 1.1–1.7, 2.1–2.7, 3.1–3.7, 4.1–4.6, 5.1–5.8, 6.1–6.6, 7.1–7.7, 8.1–8.5, 9.1–9.6, 10.1–10.4, 11.1–11.6, 12.1–12.3)
- [ ] Quality gates pass: `ruff check scripts/ tests/`, `mypy scripts/ tests/`, `black --check scripts/ tests/`
- [ ] Coverage thresholds met: lines 90%, branches 70% (`pytest --cov --cov-report=term-missing`)
- [ ] New dependencies installed and resolvable: `fastapi`, `uvicorn`, `litellm`, `httpx`
- [ ] All new files under 500 lines, all functions under 75 lines
- [ ] Combined test suite passes: all Layer 1 + Layer 2 + Layer 3 + Layer 4a tests green
- [ ] Existing Layer 2 compiler tests still pass after modification

---

## Phase Summary

```
Phase 1: Write tests (Red)    — 76 tests, all failing
Phase 2: Implement (Green)    — All tests passing
Phase 3: Refactor             — Clean up, extract, simplify
Phase 4: Documentation        — Update CLAUDE.md, planning docs
```
