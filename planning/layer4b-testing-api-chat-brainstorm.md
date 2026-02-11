# Layer 4b Brainstorm: Testing API + Manual Chat

**Status:** Brainstorming
**Scope:** HTTP endpoints for test sets, test cases, test runs, test results, run comparisons; manual chat endpoint; state persistence

---

## 1. What We Have (Foundation)

### Testing Core (Layer 3 — complete)
- **TestRunner** — orchestrates multi-turn test execution, status lifecycle (pending/running/completed/failed), per-case error isolation
- **Evaluators** — ExactMatch, Contains, SemanticSimilarity (protocol-based, pluggable)
- **TestSetGenerator** — Jinja2 template + Persona rendering into TestCase records
- **RunComparator** — per-case score diffs, threshold-based regression detection

### ORM Models (Layer 1)
- **TestSet** — id, agent_id, name, description; owns TestCases
- **TestCase** — id, test_set_id, name, turns (JSONB)
- **TestRun** — id, test_set_id, agent_id, status, started_at, completed_at; owns TestResults
- **TestResult** — id, test_run_id, test_case_id, status, scores (JSONB), transcript (JSONB)

### Repositories (Layers 1+3)
- **TestingRepository** (TestSet) — BaseRepository CRUD
- **TestCaseRepository** — BaseRepository CRUD
- **TestRunRepository** — CRUD + list_by_agent_id, list_by_test_set_id
- **TestResultRepository** — CRUD + list_by_run_id, bulk_create

### Agent Execution (Layer 4a)
- **GraphAgent** — ConversationAgent implementation wrapping compiled LangGraph
- **NodeExecutor** — builds node functions with prompt rendering, knowledge retrieval, LLM calls
- **LiteLLMProvider** — LLM abstraction via litellm
- **Existing execution endpoint** — `POST /api/agents/{id}/execute` (single message, no history persistence)

### API Patterns (Layer 4a)
- FastAPI with `create_app()` factory
- Dependency injection via `Depends()` functions
- Pydantic schemas (`*Create`, `*Update`, `*Response`, `*ListResponse`)
- Exception handlers mapping domain exceptions to HTTP status codes
- Test pattern: `StubRepo` + `TestClient` with `dependency_overrides`

---

## 2. What Layer 4b Needs to Deliver

### 2.1 Testing API Endpoints

CRUD for the four testing entities, plus service orchestration:

**Test Sets:**
- `POST /api/test-sets` — create a test set (agent_id, name, description)
- `GET /api/test-sets` — list test sets (pagination, optional agent_id filter)
- `GET /api/test-sets/{id}` — get test set detail
- `PUT /api/test-sets/{id}` — update test set
- `DELETE /api/test-sets/{id}` — soft-delete test set

**Test Cases:**
- `POST /api/test-sets/{test_set_id}/test-cases` — create a test case (name, turns)
- `GET /api/test-sets/{test_set_id}/test-cases` — list test cases in a set
- `GET /api/test-cases/{id}` — get test case detail
- `PUT /api/test-cases/{id}` — update test case
- `DELETE /api/test-cases/{id}` — soft-delete test case

**Test Case Generation:**
- `POST /api/test-sets/{test_set_id}/generate` — generate test cases from template + personas (uses TestSetGenerator)

**Test Runs:**
- `POST /api/test-sets/{test_set_id}/runs` — start a test run (kicks off TestRunner against an agent)
- `GET /api/test-runs` — list test runs (optional test_set_id, agent_id filters)
- `GET /api/test-runs/{id}` — get test run detail (with status, timestamps)

**Test Results:**
- `GET /api/test-runs/{run_id}/results` — list results for a run
- `GET /api/test-results/{id}` — get result detail (scores, transcript)

**Run Comparison:**
- `POST /api/test-runs/compare` — compare two runs (uses RunComparator)

### 2.2 Manual Chat Endpoint

Interactive agent conversation with history:

**Option A: WebSocket**
- `WS /api/agents/{id}/chat` — bidirectional, real-time message exchange
- Client sends messages, receives responses as they arrive
- Server maintains conversation state per connection
- Connection close = reset

**Option B: SSE (Server-Sent Events)**
- `POST /api/agents/{id}/chat` — send message, get streaming response via SSE
- Requires session management (client passes session_id)
- More HTTP-friendly, easier to test

**Option C: REST polling**
- `POST /api/agents/{id}/chat/sessions` — create session
- `POST /api/agents/{id}/chat/sessions/{session_id}/messages` — send message, get response
- `GET /api/agents/{id}/chat/sessions/{session_id}/messages` — get history
- `DELETE /api/agents/{id}/chat/sessions/{session_id}` — end session (reset)
- Simplest to implement and test, stateless on server per-request

### 2.3 State Persistence

Decided in CLAUDE.md: LangGraph MemorySaver for chat, PostgresSaver for test runs.

- **Chat:** MemorySaver stores conversation state in memory — sufficient for local single-user tool. Session lifetime = server lifetime. No database persistence for chat history (this is ephemeral manual testing).
- **Test runs:** Already persisted via TestRun/TestResult ORM models through repositories. PostgresSaver may add LangGraph checkpoint persistence if we need graph state recovery during test execution. Question: do we need this, or are the existing repos sufficient?

---

## 3. Key Design Questions

### Q1: Manual chat — WebSocket, SSE, or REST?

| Approach | Pros | Cons |
|----------|------|------|
| **WebSocket** | Real-time bidirectional, natural chat UX, connection = session | Harder to test with TestClient, requires ws:// handling, more complex error handling |
| **SSE** | Streaming responses, HTTP-friendly | Still needs session management, one-directional server→client |
| **REST** | Simplest implementation, easy to test, matches existing patterns | No streaming, slightly higher latency feel, explicit session management |

**Recommendation:** REST for now. This is a local developer tool — latency is negligible. REST matches our existing patterns, is trivial to test with TestClient, and the frontend (Layer 4c) can easily upgrade to WebSocket later if streaming UX is needed. The session abstraction remains the same either way.

### Q2: Test run execution — synchronous or async?

TestRunner.run() is synchronous and blocks until all test cases complete. For the API:

| Approach | Pros | Cons |
|----------|------|------|
| **Synchronous** | Simple, consistent with Layer 3, no background task infra | Blocks the HTTP request; long test sets = timeout |
| **Fire-and-forget + polling** | Non-blocking; client polls GET /test-runs/{id} for status | Needs threading or background task mechanism |

**Recommendation:** Synchronous for now. CLAUDE.md says "Local developer tool — synchronous execution sufficient" and "Task Queue: Not needed". If test sets are large, we can add `BackgroundTasks` later (FastAPI built-in). The TestRun status lifecycle (pending→running→completed) already supports polling — clients could POST to start, get back the run_id, then poll status. But the actual execution still blocks the POST handler for now.

**Alternative:** Use FastAPI `BackgroundTasks` to run TestRunner.run() in background. The POST returns immediately with `status="pending"`. Client polls GET for completion. This is minimal complexity and doesn't require a task queue.

### Q3: How does the test run endpoint create a ConversationAgent?

TestRunner.run() requires a `ConversationAgent` instance. The API needs to:
1. Look up the agent by ID
2. Compile its graph (GraphCompiler)
3. Build node functions (NodeExecutor)
4. Create a GraphAgent wrapping the compiled graph

This is the same wiring as the execution endpoint's `graph_agent_factory`. We should reuse that factory pattern:
- Inject a `graph_agent_factory` dependency (same as execution router)
- The factory takes agent_id, returns a GraphAgent
- For tests, inject a stub factory returning a FakeAgent

### Q4: How does the test run endpoint select evaluators?

Options:
- **A: Client specifies evaluator names in request** — `{"evaluators": ["exact_match", "contains"]}`
- **B: Derive from test cases** — scan all test cases' turn evaluator fields, auto-resolve
- **C: Registry + request** — maintain evaluator registry, client picks from available

**Recommendation:** Option A — client passes evaluator names. The API resolves names to instances from a built-in registry (`{"exact_match": ExactMatchEvaluator(), "contains": ContainsEvaluator(), ...}`). This keeps it simple and explicit.

### Q5: Do we need LangGraph MemorySaver / PostgresSaver?

- **MemorySaver for chat:** Yes, but only as an in-memory dict mapping session_id → GraphAgent instance. We don't need LangGraph's built-in MemorySaver — our GraphAgent already manages `_messages` internally. A simple dict cache suffices.
- **PostgresSaver for test runs:** No additional persistence needed. TestRun/TestResult models already persist everything. LangGraph checkpointing adds complexity without benefit for our use case (we don't need to resume interrupted test runs).

**Recommendation:** Skip LangGraph persistence. Use a simple in-memory session store for chat. Use existing ORM persistence for test runs.

### Q6: Chat session lifecycle?

- Sessions are ephemeral (in-memory only)
- Create session → get session_id
- Send messages → get responses (GraphAgent.send())
- Delete session → GraphAgent.reset() + remove from store
- Server restart = all sessions lost (acceptable for local dev tool)

---

## 4. Module Breakdown

### Module 1: Test Set API
- Router: `scripts/api/routers/test_sets.py`
- Schemas: `scripts/api/schemas/test_sets.py`
- Dependencies: TestingRepository (TestSet CRUD)
- 5 endpoints: create, list, get, update, delete

### Module 2: Test Case API
- Router: `scripts/api/routers/test_cases.py`
- Schemas: `scripts/api/schemas/test_cases.py`
- Dependencies: TestCaseRepository
- 5 endpoints: create (nested under test set), list (nested), get, update, delete

### Module 3: Test Generation API
- Router: part of test_cases router or separate
- Schemas: generation request (template, personas)
- Dependencies: TestSetGenerator, TestCaseRepository
- 1 endpoint: POST generate

### Module 4: Test Run API
- Router: `scripts/api/routers/test_runs.py`
- Schemas: `scripts/api/schemas/test_runs.py`
- Dependencies: TestRunRepository, TestRunner, graph_agent_factory, evaluator registry
- 3 endpoints: start run, list runs, get run detail

### Module 5: Test Result API
- Router: `scripts/api/routers/test_results.py`
- Schemas: `scripts/api/schemas/test_results.py`
- Dependencies: TestResultRepository
- 2 endpoints: list by run, get detail

### Module 6: Run Comparison API
- Router: part of test_runs router
- Schemas: comparison request/response
- Dependencies: RunComparator
- 1 endpoint: POST compare

### Module 7: Manual Chat API
- Router: `scripts/api/routers/chat.py`
- Schemas: `scripts/api/schemas/chat.py`
- Dependencies: graph_agent_factory, in-memory session store
- 4 endpoints: create session, send message, get history, delete session

---

## 5. Dependency Injection Additions

New dependency functions needed in `dependencies.py`:

```
get_testing_repo()         → TestingRepository (TestSet)
get_test_case_repo()       → TestCaseRepository
get_test_run_repo()        → TestRunRepository
get_test_result_repo()     → TestResultRepository
get_test_runner()          → TestRunner (wired with repos)
get_test_set_generator()   → TestSetGenerator (wired with test_case_repo)
get_run_comparator()       → RunComparator (wired with repos)
get_evaluator_registry()   → dict[str, Evaluator]
get_chat_session_store()   → ChatSessionStore
```

---

## 6. New Exception Handlers

- `ValueError` → 422 (invalid comparison, bad template, etc.)
- Existing handlers cover: EntityNotFoundError (404), DuplicateEntityError (409), ForeignKeyViolationError (409)

---

## 7. Risks and Mitigations

| Risk | Mitigation |
|------|------------|
| Test run blocks HTTP request for too long | Use BackgroundTasks or accept synchronous for MVP |
| Chat session memory leak | Implement max sessions + LRU eviction, or accept for local tool |
| Evaluator registry grows complex | Keep it simple — hardcoded dict of built-in evaluators |
| SemanticSimilarityEvaluator needs EmbeddingProvider | Wire through dependency injection, same as knowledge pipeline |

---

## 8. What's NOT in Scope

- Frontend (Layer 4c)
- Authentication/authorisation (local tool)
- Concurrent/async test execution optimisation
- LLM-as-judge evaluator
- Export/import of test sets
- Test scheduling/triggers

---

## 9. Recommended Implementation Order

1. **Test Set + Test Case CRUD** — straightforward, follows agents/graphs pattern
2. **Test Result endpoints** — read-only, simple
3. **Test Run endpoints** — involves wiring TestRunner, evaluator registry, agent factory
4. **Test Generation endpoint** — wires TestSetGenerator
5. **Run Comparison endpoint** — wires RunComparator
6. **Chat endpoints** — new pattern (session store), most novel

---

## 10. Open Questions for Design Phase

1. Should test run execution be synchronous (block POST) or use BackgroundTasks?
2. Should chat use REST sessions or WebSocket? (Recommendation: REST)
3. Should we add a `GET /api/evaluators` endpoint listing available evaluators?
4. Should test set listing support filtering by agent_id? (Probably yes)
5. Should we add a `POST /api/test-runs/{id}/cancel` endpoint? (Nice-to-have)
