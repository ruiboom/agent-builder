# Layer 4a: API + Real Execution Core — Design Document

**Status**: In Review

---

## 1. Problem Statement

### 1.1 Current Situation

Layers 1–3 deliver data persistence, domain services, and a testing framework — all consumed programmatically through Python imports. No HTTP interface exists, so nothing outside this codebase can interact with it. Additionally, the graph compiler produces structural skeletons with placeholder node functions — no real LLM calls are made, no knowledge retrieval happens during execution, and no prompt templates are resolved at runtime.

**Evidence:**

- No `scripts/api/` directory exists — no routes, no serialisation, no HTTP error handling
- `GraphCompiler._make_placeholder()` returns a lambda that passes state through unchanged — nodes do nothing
- `ConversationAgent` protocol exists but the only implementation is the test fake (`FakeAgent`)
- `VectorSearch`, `PromptService`, and the compiled graph are independent — nothing orchestrates them into a working agent
- All service interaction requires importing Python classes and constructing dependency trees manually

### 1.2 Root Cause

Layers 1–3 were scoped to build foundation, domain logic, and testing infrastructure without committing to HTTP framework, LLM provider, or execution orchestration decisions. Those decisions are now made (FastAPI, LiteLLM, local deployment). Layer 4a connects everything.

---

## 2. Goals & Non-Goals

### 2.1 Goals

**Primary:**

1. Expose all existing services (agents, graphs, knowledge, prompts) through a FastAPI REST API with Pydantic request/response schemas
2. Implement an `LLMProvider` protocol with a LiteLLM-backed implementation that makes real LLM calls
3. Replace graph placeholder nodes with executable functions that resolve prompts, retrieve knowledge, and call the LLM
4. Implement a `GraphAgent` that satisfies the `ConversationAgent` protocol by executing a compiled LangGraph graph
5. Wire FastAPI dependency injection to construct services with real repositories, providers, and database sessions

**Secondary:**

- Map domain exceptions (`EntityNotFoundError`, `DuplicateEntityError`, `GraphNotValidatedError`) to appropriate HTTP status codes
- Provide OpenAPI documentation automatically via FastAPI
- Establish the API routing structure for Layer 4b to extend (testing, chat endpoints)

### 2.2 Explicitly Out of Scope

- Testing API endpoints (test sets, runs, results, comparison)
  - **Reason:** Deferred to Layer 4b. This layer focuses on CRUD and execution.
- Manual chat endpoint (WebSocket/SSE)
  - **Reason:** Deferred to Layer 4b. Requires state persistence decisions applied to real-time interaction.
- React frontend
  - **Reason:** Deferred to Layer 4c. API-first design; frontend consumes the API.
- LangGraph checkpointer/state persistence
  - **Reason:** Deferred to Layer 4b. Layer 4a uses in-memory state within a single request/execution.
- Authentication and authorisation
  - **Reason:** Not needed. Local developer tool, single user.
- LLM-as-judge evaluator
  - **Reason:** Deferred. The `Evaluator` protocol supports adding one later. Layer 4a focuses on agent execution, not evaluation.
- Concurrent/async execution
  - **Reason:** Synchronous is sufficient. The project uses sync repositories and sync services throughout.
- Streaming responses
  - **Reason:** Deferred. Initial implementation returns complete responses. Streaming is an optimisation for Layer 4b/4c.

### 2.3 Acceptance Criteria

**API:**

- `GET /api/agents` returns a paginated list of agents
- `POST /api/agents` creates an agent, returns 201
- `GET /api/agents/{id}` returns agent detail, 404 if not found
- `PUT /api/agents/{id}` updates an agent
- `DELETE /api/agents/{id}` soft-deletes an agent
- Same CRUD pattern for graphs, nodes, edges, knowledge bases, documents, and prompts
- `POST /api/graphs/{id}/validate` triggers graph validation, returns validation result
- `POST /api/graphs/{id}/compile` triggers compilation (validates first), returns success/failure
- `POST /api/documents/{id}/ingest` triggers the knowledge pipeline for a document
- `POST /api/prompts/{id}/activate` activates a prompt version
- `POST /api/prompts/{id}/render` renders a prompt with provided variables
- `POST /api/agents/{id}/execute` sends a message to a compiled agent graph, returns the response
- All endpoints return JSON with consistent error format
- Domain exceptions map to HTTP status codes (404, 409, 422)

**LLM Provider:**

- `LLMProvider` protocol defines `complete(messages, model, temperature) -> str`
- `LiteLLMProvider` implements the protocol using LiteLLM's `completion()` function
- Model name and API keys configurable via environment variables
- Provider is injectable via constructor (testable with stubs)

**Graph Execution:**

- `GraphAgent` implements `ConversationAgent` protocol (`send`, `reset`)
- `GraphAgent` wraps a compiled LangGraph graph and executes it with real node functions
- Node functions resolve prompt templates, retrieve knowledge context, and call the LLM provider
- `GraphAgent` maintains conversation history (message list) across `send()` calls within a session
- `reset()` clears conversation history

---

## 3. Proposed Solution

### 3.1 Overview

Layer 4a adds two new modules: an API layer (`scripts/api/`) and an agent execution module (`scripts/core/agent/`). The API layer wraps all existing services in FastAPI routes with Pydantic schemas. The agent execution module provides the `LLMProvider` protocol, its LiteLLM implementation, and a `GraphAgent` that connects compiled graphs to real execution.

The API layer uses FastAPI's dependency injection to construct services per-request: a database session is created, repositories are instantiated with that session, and services are instantiated with those repositories. This mirrors the manual construction done in tests but automates it for HTTP requests.

### 3.2 Key Design Decisions

#### Decision 1: API Framework — FastAPI with sync endpoints

**Category:** Architectural
**Choice:** FastAPI with synchronous endpoint functions. Despite FastAPI being async-capable, all endpoints use `def` (not `async def`) because all underlying services, repositories, and database access are synchronous.
**Rationale:** The entire codebase is synchronous (Layer 1–3 design decision). Using `async def` with synchronous database calls would block the event loop. FastAPI handles sync functions by running them in a thread pool, which is the correct pattern here.

**Rejected:**

- Async endpoints with async SQLAlchemy: would require rewriting all repositories and services — massive scope change
- Django: heavier, admin panel not needed for local tool, ORM conflicts with existing SQLAlchemy
- Litestar: less ecosystem than FastAPI, team less familiar

**Plan Handoff:**

- **Affects:** `scripts/api/`
- **Constraint:** All endpoint functions are `def`, not `async def`
- **Reversibility:** Simple rollback

#### Decision 2: LLM Provider — LiteLLM behind a protocol

**Category:** Integration
**Choice:** Define an `LLMProvider` protocol with a `complete()` method. First implementation uses LiteLLM's `completion()` function, which provides a unified interface across OpenAI, Anthropic, Google, and other providers.
**Rationale:** LiteLLM handles provider differences (auth, message format, response parsing) so we don't need per-provider adapters. The protocol allows test stubs and future direct-SDK implementations.

**Rejected:**

- Direct OpenAI SDK: limits to one provider, requires adapter code for others
- LangChain chat models: heavy dependency, opinionated patterns that conflict with our protocol-based design
- No abstraction (raw HTTP calls): too much boilerplate per provider

**Plan Handoff:**

- **Affects:** `scripts/core/agent/llm.py`
- **Constraint:** Protocol must match LiteLLM's sync `completion()` interface
- **Reversibility:** Simple rollback — protocol isolates the choice

#### Decision 3: Graph Execution — Node functions resolve prompt + knowledge + LLM

**Category:** Architectural
**Choice:** Replace placeholder node functions with real executors. Each node function:
1. Looks up the node's prompt template via `PromptService.render()`
2. Optionally retrieves relevant knowledge chunks via `VectorSearch`
3. Calls `LLMProvider.complete()` with the rendered prompt and conversation history
4. Returns the LLM response as the node's output

The `GraphAgent` wraps the compiled graph and manages conversation state (message history). It implements `ConversationAgent` so the existing `TestRunner` works without modification.

**Rationale:** This is the minimum viable integration that makes agents actually work. Each node function has clear, testable responsibilities. The `GraphAgent` bridges between the `ConversationAgent` protocol (used by the test framework) and the LangGraph execution engine.

**Rejected:**

- LangChain agent executor: adds opinionated execution patterns, hard to test
- Custom execution loop (no LangGraph): loses the graph structure users designed
- Node functions that call LLM directly without prompt/knowledge: loses the point of the builder tool

**Plan Handoff:**

- **Affects:** `scripts/core/agent/executor.py`, `scripts/core/agent/agent.py`
- **Constraint:** Node functions must be injectable with prompt service, vector search, and LLM provider
- **Reversibility:** Moderate — touches graph compilation

#### Decision 4: Dependency Injection — FastAPI Depends with session-per-request

**Category:** Architectural
**Choice:** Use FastAPI's `Depends()` system. A `get_session` dependency yields a SQLAlchemy session per request. Repository dependencies depend on the session. Service dependencies depend on repositories. This creates a clean dependency tree resolved per-request.

**Rationale:** Matches the existing constructor-injection pattern from Layers 1–3. No new DI framework needed. FastAPI's built-in `Depends()` handles the lifecycle (session created at request start, committed/rolled back at end).

**Rejected:**

- Manual construction in each endpoint: repetitive, error-prone
- Third-party DI container (dependency-injector, lagom): unnecessary complexity for a local tool
- Global singletons: breaks session-per-request pattern, not thread-safe

**Plan Handoff:**

- **Affects:** `scripts/api/dependencies.py`
- **Constraint:** Session lifecycle managed by the dependency, not by services
- **Reversibility:** Simple rollback

#### Decision 5: Pydantic Schemas — Separate from ORM models

**Category:** Data
**Choice:** Define Pydantic models in `scripts/api/schemas/` for request/response serialisation. These are separate from SQLAlchemy ORM models. Conversion happens in the API layer.
**Rationale:** ORM models have relationships, lazy loading, and internal state that shouldn't leak into API responses. Pydantic models define the API contract explicitly. This also prevents circular serialisation issues with bidirectional relationships.

**Rejected:**

- SQLAlchemy model serialisation (e.g., `model.__dict__`): leaks internal state, no validation
- Shared Pydantic/SQLAlchemy models (SQLModel): couples API contract to database schema, hard to evolve independently

**Plan Handoff:**

- **Affects:** `scripts/api/schemas/`
- **Constraint:** One schema module per domain (agents, graphs, knowledge, prompts)
- **Reversibility:** Simple rollback

---

### 3.3 Architecture

**Components:**

| Component | Responsibility | Dependencies |
|-----------|---------------|-------------|
| `scripts/api/main.py` | FastAPI app creation, router registration, exception handlers, lifespan | All routers |
| `scripts/api/dependencies.py` | FastAPI dependency functions for session, repos, services | `database.py`, all repositories, all services |
| `scripts/api/exceptions.py` | Exception-to-HTTP-response mapping | Domain exceptions |
| `scripts/api/routers/agents.py` | Agent CRUD endpoints | `AgentRepository` |
| `scripts/api/routers/graphs.py` | Graph CRUD + validate + compile endpoints | `GraphRepository`, `GraphValidator`, `GraphCompiler` |
| `scripts/api/routers/nodes.py` | Node CRUD endpoints (scoped to graph) | `GraphRepository` (node operations via graph) |
| `scripts/api/routers/edges.py` | Edge CRUD endpoints (scoped to graph) | `GraphRepository` (edge operations via graph) |
| `scripts/api/routers/knowledge.py` | Knowledge base CRUD + document CRUD + ingest endpoint | `KnowledgeRepository`, `DocumentRepository`, `KnowledgePipeline` |
| `scripts/api/routers/prompts.py` | Prompt CRUD + activate + rollback + render endpoints | `PromptRepository`, `PromptService` |
| `scripts/api/routers/execution.py` | Agent execution endpoint (send message, get response) | `GraphAgent`, `GraphCompiler` |
| `scripts/api/schemas/` | Pydantic request/response models per domain | None |
| `scripts/core/agent/__init__.py` | Module init | — |
| `scripts/core/agent/llm.py` | `LLMProvider` protocol + `LiteLLMProvider` implementation | litellm |
| `scripts/core/agent/executor.py` | `NodeExecutor` — builds real node functions for compiled graphs | `PromptService`, `VectorSearch`, `LLMProvider` |
| `scripts/core/agent/agent.py` | `GraphAgent` — `ConversationAgent` implementation wrapping a compiled graph | `GraphCompiler`, `NodeExecutor` |

**Data Flow — API Request:**

1. HTTP request arrives at a FastAPI endpoint
2. FastAPI resolves dependencies: `get_session()` → `get_agent_repo(session)` → endpoint receives repo
3. Endpoint calls repository/service methods
4. Endpoint converts ORM model to Pydantic schema
5. FastAPI serialises to JSON response

**Data Flow — Agent Execution:**

1. `POST /api/agents/{id}/execute` with `{"message": "Hello"}`
2. Endpoint resolves `GraphAgent` dependency for the agent
3. `GraphAgent.send("Hello")`:
   a. Appends user message to conversation history
   b. Invokes the compiled LangGraph graph with current state
   c. Graph routes to entry node → node function executes:
      - Renders prompt template with conversation history as context
      - Optionally retrieves knowledge chunks relevant to the message
      - Calls `LLMProvider.complete()` with rendered prompt + history
      - Returns LLM response
   d. Graph routes through subsequent nodes (if multi-node) until exit
   e. Extracts final response from graph output
4. Response returned as `{"response": "Hi there!", "conversation_id": "..."}`

**Data Flow — Graph Validation + Compilation:**

1. `POST /api/graphs/{id}/validate` → calls `GraphValidator.validate(graph_id)` → returns `ValidationResult` as JSON
2. `POST /api/graphs/{id}/compile` → calls `GraphValidator.validate()` first, then `GraphCompiler.compile()` → returns success status
3. Compilation now produces a graph with real node functions (via `NodeExecutor`) instead of placeholders

**Integration Points:**

- Layer 1–3 services
  - **Interface:** Constructor-injected via FastAPI `Depends()`
  - **Contract:** All existing service interfaces unchanged
- LiteLLM
  - **Interface:** `litellm.completion(model, messages)` called within `LiteLLMProvider`
  - **Contract:** Requires `LITELLM_MODEL` and provider-specific API key env vars (e.g., `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`)
- FastAPI
  - **Interface:** Decorators on endpoint functions, Pydantic model validation
  - **Contract:** Sync endpoints, JSON request/response, OpenAPI auto-generation

---

### 3.4 Data Model

**New Entities:**

No new database tables. Layer 4a adds no persistent state beyond what Layers 1–3 define.

The following non-persisted types support the new modules:

```python
# LLM Provider protocol
@runtime_checkable
class LLMProvider(Protocol):
    def complete(
        self,
        messages: list[dict[str, str]],
        model: str | None = None,
        temperature: float = 0.7,
    ) -> str: ...

# Node execution context — passed to node functions
@dataclass
class NodeContext:
    prompt_service: PromptService
    vector_search: VectorSearch | None
    llm_provider: LLMProvider
    knowledge_base_id: UUID | None

# Agent state flowing through LangGraph
class AgentState(TypedDict):
    messages: list[dict[str, str]]
    current_response: str
```

**Pydantic Schemas (API layer):**

```python
# Request/response schemas — one module per domain
# Example for agents:
class AgentCreate(BaseModel):
    name: str
    description: str | None = None

class AgentUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    status: str | None = None

class AgentResponse(BaseModel):
    id: UUID
    name: str
    description: str | None
    status: str
    created_at: datetime
    updated_at: datetime

class AgentListResponse(BaseModel):
    items: list[AgentResponse]
    total: int

# Execution schemas:
class ExecuteRequest(BaseModel):
    message: str

class ExecuteResponse(BaseModel):
    response: str
```

Similar schemas for Graph, Node, Edge, KnowledgeBase, Document, Prompt — each with Create, Update, and Response variants.

**Modified Entities:**

- No schema changes to existing models.
- `GraphCompiler.compile()` behaviour changes: instead of placeholder functions, nodes receive real executor functions. This is a code change, not a data model change.

**State Requirements:**

- `GraphAgent` conversation history is transient — in-memory per instance, cleared on `reset()`
- Compiled graph objects are transient — produced on demand per execution request
- API session lifecycle: created per request, committed on success, rolled back on error
- LLM provider is stateless — each `complete()` call is independent

---

### 3.5 User Experience

Layer 4a introduces the first user-facing interface: an HTTP API. Users interact via `curl`, Postman, or the React frontend (Layer 4c).

**User Journey — Create and Test an Agent:**

1. Create an agent: `POST /api/agents` with name and description
2. Create a graph for the agent: `POST /api/graphs` with agent_id
3. Add nodes: `POST /api/graphs/{id}/nodes` with node type, configuration
4. Add edges: `POST /api/graphs/{id}/edges` with source/target node IDs
5. Validate: `POST /api/graphs/{id}/validate` — fix any structural errors
6. Create a prompt template: `POST /api/prompts` with agent_id, name, content, variables
7. Activate the prompt: `POST /api/prompts/{id}/activate`
8. Optionally add knowledge: create knowledge base, upload document, trigger ingestion
9. Execute: `POST /api/agents/{id}/execute` with a message — get the agent's response

**API Design Conventions:**

- RESTful resource paths: `/api/{resource}` for collections, `/api/{resource}/{id}` for individuals
- Action endpoints use POST: `/api/graphs/{id}/validate`, `/api/prompts/{id}/activate`
- Consistent error responses: `{"detail": "message", "error_type": "not_found"}`
- Pagination via query params: `?limit=20&offset=0`
- All timestamps in ISO 8601 UTC format

---

### 3.6 Error Handling & Edge Cases

**Error Scenarios:**

| Error Condition | HTTP Status | Response Body | Domain Exception |
|---|---|---|---|
| Agent not found | 404 | `{"detail": "Agent not found", "error_type": "not_found"}` | `EntityNotFoundError` |
| Duplicate agent name | 409 | `{"detail": "Agent with this name already exists", "error_type": "duplicate"}` | `DuplicateEntityError` |
| Graph validation fails | 422 | `{"detail": "Graph validation failed", "errors": [...]}` | N/A (validation result) |
| Compile unvalidated graph | 422 | `{"detail": "Graph has not been validated"}` | `GraphNotValidatedError` |
| Foreign key violation | 409 | `{"detail": "Referenced entity does not exist", "error_type": "foreign_key"}` | `ForeignKeyViolationError` |
| Prompt template undefined variable | 422 | `{"detail": "Undefined variable: foo"}` | `jinja2.UndefinedError` |
| Document ingestion fails | 500 | `{"detail": "Ingestion failed: ..."}` | Provider-specific error |
| LLM provider error (rate limit, auth) | 502 | `{"detail": "LLM provider error: ..."}` | LiteLLM exception |
| Agent has no compiled graph | 422 | `{"detail": "Agent has no compiled graph"}` | N/A (checked in endpoint) |
| Invalid request body | 422 | Pydantic validation errors (auto-generated by FastAPI) | N/A |

**Edge Cases:**

- Agent with no graph
  - **Handling:** Execution endpoint returns 422. CRUD operations work normally.
- Graph with no nodes
  - **Handling:** Validation returns errors (no entry node). Cannot compile.
- Node with no prompt configuration
  - **Handling:** Node executor skips prompt rendering, passes messages directly to LLM.
- Knowledge base with no documents
  - **Handling:** Knowledge retrieval returns empty results. Node proceeds without context.
- LLM provider returns empty response
  - **Handling:** `GraphAgent` returns empty string. Not an error — the LLM chose to say nothing.
- Multiple requests to the same agent concurrently
  - **Handling:** Each request gets its own `GraphAgent` instance (no shared state). Thread-safe by design.
- Execution of an agent whose graph was modified after compilation
  - **Handling:** Graph is compiled fresh per execution request. No stale compilation cache.

---

### 3.7 Security & Privacy

**Security Considerations:**

- LLM API keys in environment variables
  - **Mitigation:** Read from `os.environ`, never stored in database or logs. FastAPI does not expose env vars in responses.
- Prompt injection via user messages
  - **Mitigation:** Out of scope for Layer 4a. This is an inherent LLM risk. The prompt template design can include guardrails, but enforcing them is the prompt author's responsibility.
- SQL injection via API parameters
  - **Mitigation:** All database access through SQLAlchemy parameterised queries via repositories. FastAPI+Pydantic validates input types before they reach service code.
- Jinja2 template injection
  - **Mitigation:** Same as Layers 2–3. Prompt authors are trusted. Single-user, local application.

**Privacy Implications:**

- Conversation history sent to external LLM providers
  - **Approach:** User explicitly configures which LLM provider to use. All messages sent to the configured provider. No additional data collection.
- API responses contain database content (prompts, documents, agent configs)
  - **Approach:** Local tool, no network exposure by default. User controls which port to bind and who can access.

---

### 3.8 Performance Mitigations

**API Layer:**

- Session-per-request via FastAPI dependency injection — no connection pooling issues
- Pydantic model serialisation is fast (Rust-based in v2)
- Pagination on all list endpoints to prevent unbounded queries

**LLM Execution:**

- LLM calls are the bottleneck (seconds per call). No optimisation possible at this layer beyond:
  - Keeping message history pruned (configurable max history length)
  - Single LLM call per node (not per turn)
- Graph compilation is fast (milliseconds) — no caching needed

**Explicitly Not Optimising:**

- Response streaming — deferred to Layer 4b
- LLM response caching — non-deterministic by nature, caching is misleading
- Parallel node execution — LangGraph handles this if graph structure allows, but we don't optimise for it
- Database connection pooling — single-user tool, connection reuse via session factory is sufficient

---

## 4. Dependencies & Constraints

### 4.1 External Dependencies

- fastapi
  - **Purpose:** HTTP framework, routing, dependency injection, OpenAPI docs
- uvicorn
  - **Purpose:** ASGI server to run FastAPI
- pydantic (v2)
  - **Purpose:** Request/response validation and serialisation (bundled with FastAPI)
- litellm
  - **Purpose:** Unified LLM provider interface (OpenAI, Anthropic, Google, etc.)
- httpx
  - **Purpose:** FastAPI test client (for API endpoint tests)
- All Layer 1–3 dependencies unchanged
  - **Purpose:** ORM, migrations, driver, vector support, embeddings, Jinja2, LangGraph, tooling

### 4.2 Technical Constraints

- Synchronous endpoints throughout
  - **Impact:** All endpoint functions use `def`, not `async def`. FastAPI runs them in a thread pool.
- Existing Layer 1–3 code unchanged
  - **Impact:** API layer wraps existing services. No modifications to repositories, models, or existing services.
- Exception to above: `GraphCompiler.compile()` behaviour updated
  - **Impact:** Instead of placeholder node functions, the compiler accepts a `NodeExecutor` to build real node functions. This is the only Layer 2 code change.
- Constructor-injected dependencies for all new code
  - **Impact:** Same pattern as Layers 1–3. FastAPI `Depends()` handles construction.
- Files <= 500 lines, functions <= 75 lines
  - **Impact:** Each router in its own file. Schemas split by domain.
- Environment variables for configuration
  - **Impact:** `DATABASE_URL`, `LITELLM_MODEL`, provider API keys. No `.env` file handling (user sets vars directly).

### 4.3 Compatibility Requirements

- Layer 1–3 service interfaces
  - **Requirement:** All existing services consumed through their current public methods. No changes to service signatures.
  - **Reason:** Layers 1–3 are complete and tested.
- `ConversationAgent` protocol
  - **Requirement:** `GraphAgent` implements the existing protocol. The test framework (`TestRunner`) can use `GraphAgent` without modification.
  - **Reason:** Protocol-based design enables this exact integration.
- `EmbeddingProvider` protocol
  - **Requirement:** Same `SentenceTransformerProvider` used for knowledge retrieval during agent execution.
  - **Reason:** Reuse existing infrastructure.

---

## 5. Testing Strategy Principles

### 5.1 Testability Requirements

- API endpoints tested via FastAPI `TestClient` with injected stub dependencies (no real database, no real LLM)
- `LiteLLMProvider` tested with a mock of `litellm.completion()` — verifies correct argument passing
- `GraphAgent` tested with a stub `LLMProvider` that returns canned responses — verifies conversation flow
- `NodeExecutor` tested with stub prompt service, vector search, and LLM provider — verifies node function behaviour
- Exception handlers tested by raising domain exceptions in stubs and asserting HTTP status codes

### 5.2 Test Coverage Areas

**Functional:**

- Each CRUD endpoint (agents, graphs, nodes, edges, knowledge bases, documents, prompts) returns correct responses for create, read, update, delete, list
- Validation endpoint returns correct error structure
- Compilation endpoint rejects unvalidated graphs
- Execution endpoint sends message to agent and returns response
- Prompt activate/rollback/render endpoints work correctly
- Document ingest endpoint triggers pipeline
- `LiteLLMProvider.complete()` calls litellm with correct parameters and returns response text
- `GraphAgent.send()` appends to history, invokes graph, returns response
- `GraphAgent.reset()` clears conversation history
- `NodeExecutor` builds node functions that call prompt service + LLM

**Non-Functional:**

- 404 returned for missing entities
- 409 returned for duplicate names
- 422 returned for validation errors
- 502 returned for LLM provider errors
- Pydantic validation rejects malformed requests

**Integration:**

- End-to-end: create agent → add graph → add nodes/edges → validate → compile → execute → get LLM response (with stub LLM)

### 5.3 Test Data Requirements

- Stub `LLMProvider` that returns configurable responses
- FastAPI `TestClient` with dependency overrides for session, repositories, services
- Agent/graph/node/edge fixtures for API testing
- Prompt template fixtures for render testing
- Document fixtures for ingestion testing

---

## 6. Migration

### 6.1 Migration Requirements

N/A — Layer 4a adds no new database tables or columns. The API layer wraps existing schema.

**Data Migration:**

- N/A — no schema changes.

**Feature Migration:**

- N/A — no existing HTTP interface to replace. Layer 4a introduces the first API.

**Dependency Migration:**

- New packages added to `pyproject.toml`: `fastapi`, `uvicorn`, `litellm`, `httpx` (dev)

---

## 7. Open Questions

All resolved during brainstorming.

- **Q1:** Should the API be async or sync?
  - **Answer:** Sync. All underlying code is synchronous. FastAPI handles sync endpoints via thread pool.

- **Q2:** Which LLM provider abstraction should we use?
  - **Answer:** LiteLLM behind an `LLMProvider` protocol. Gives provider flexibility with minimal code.

- **Q3:** How should graph compilation change for real execution?
  - **Answer:** `GraphCompiler` accepts a `NodeExecutor` that builds real node functions. The compiler's structural logic (node wiring, edge routing) stays the same; only the node function factory changes.

- **Q4:** Should compiled graphs be cached?
  - **Answer:** No. Compilation is fast. Caching adds invalidation complexity (graph edits, prompt changes) for no measured benefit.

- **Q5:** How does the `GraphAgent` maintain conversation state?
  - **Answer:** In-memory message list, passed through LangGraph state. Cleared on `reset()`. Persistence deferred to Layer 4b (checkpointer).

---

## 8. References

**Related Documents:**

- Layer 3 design: `planning/layer3-testing-infrastructure-design.md`
- Layer 2 design: `planning/layer2-agent-execution-design.md`
- Layer 1 design: `planning/layer1-foundation-design.md`
- Project overview: `CLAUDE.md`

**External Resources:**

- FastAPI documentation — routing, dependency injection, exception handling
- LiteLLM documentation — unified completion interface, supported providers
- LangGraph documentation — StateGraph execution, state management
- Pydantic v2 documentation — model validation and serialisation

---

## Approval

**Design Review:**

- [ ] Technical feasibility verified
- [ ] Security reviewed
- [ ] Performance mitigations appropriate
- [ ] Testing approach sound
- [ ] Dependencies identified
- [ ] Trade-offs acceptable
- [ ] Open questions resolved or assigned

**Approved by:** _Pending_
**Next step:** Create planning document
