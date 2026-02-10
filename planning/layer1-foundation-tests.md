# Layer 1: Foundation Test Specification

**Planning doc**: `/planning/layer1-foundation-plan.md`
**Status**: ✅ Completed

---

## Pre-Approval Checklist

Before requesting human approval, verify:

- [x] **Symmetric coverage**: Each FK constraint has a corresponding IntegrityError test (agent_id, graph_id, knowledge_base_id, source_node_id/target_node_id)
- [x] **Algorithm alignment**: Every repository method (create, get_by_id, list, update, soft_delete) has test scenarios for success and error paths
- [x] **Error path coverage**: IntegrityError (FK violations, unique constraints), DuplicateEntityError (repository translation), None return (missing ID) all tested
- [x] **Required field parity**: Each entity's required fields tested via creation scenarios; optional/nullable fields tested via default-to-None scenarios
- [x] **Boundary conditions**: Empty JSONB lists (variables=[], turns=[]), null embeddings, soft-delete idempotency all covered

**Approved by**:

### Progress Gate

```
IF this document is not approved
  → STOP. "Awaiting human approval of test manifest."

VALID: Continue.
```

---

## Coverage Target

This iteration targets the following modules from the planning document:

- `scripts/models/base.py` — DeclarativeBase, TimestampMixin, SoftDeleteMixin
- `scripts/models/agent.py` — Agent model
- `scripts/models/graph.py` — Graph, Node, Edge models
- `scripts/models/prompt.py` — Prompt model
- `scripts/models/knowledge.py` — KnowledgeBase, Document, DocumentChunk models
- `scripts/models/testing.py` — TestSet, TestCase, TestRun, TestResult models
- `scripts/storage/database.py` — Engine factory, session factory
- `scripts/storage/repositories/` — BaseRepository, AgentRepository, GraphRepository, PromptRepository, KnowledgeRepository, TestingRepository
- `scripts/storage/migrations/` — Alembic upgrade/downgrade

---

> **CRITICAL** You MUST use the `/rules/testing.md` skill when structuring tests for this document.

## Test Scenarios

Progress: Completed ✅

### Module: `scripts/models/base.py`

**Test file**: `tests/unit/models/test_base.py`

#### Test 1.1: TimestampMixin sets created_at on insert

**Plan Reference:** B1 — TimestampMixin sets `created_at` on insert
**Complexity:** Low — single column check after insert

**Description:** Inserting an entity with TimestampMixin populates `created_at` with a datetime.

**Setup:**
- Create an entity that inherits TimestampMixin
- Flush to database

**Input:**
- Standard entity creation with required fields

**Expected Output:**
- `created_at` is a `datetime`, not None

---

#### Test 1.2: TimestampMixin sets updated_at on insert

**Plan Reference:** B2 — TimestampMixin sets `updated_at` on insert
**Complexity:** Low — single column check after insert

**Description:** Inserting an entity with TimestampMixin populates `updated_at` with a datetime.

**Setup:**
- Create an entity that inherits TimestampMixin
- Flush to database

**Input:**
- Standard entity creation with required fields

**Expected Output:**
- `updated_at` is a `datetime`, not None

---

#### Test 1.3: TimestampMixin updates updated_at on modification

**Plan Reference:** B3 — TimestampMixin updates `updated_at` on modification
**Complexity:** Medium — requires two flushes and timestamp comparison

**Description:** Modifying an entity changes `updated_at` but leaves `created_at` unchanged.

**Setup:**
- Create entity, flush, record both timestamps
- Modify a field, flush again

**Input:**
- Field modification on existing entity

**Expected Output:**
- `updated_at` differs from original value
- `created_at` remains the same

---

#### Test 1.4: SoftDeleteMixin defaults deleted_at to None

**Plan Reference:** B4 — SoftDeleteMixin defaults `deleted_at` to None
**Complexity:** Low — single column check after insert

**Description:** A new entity has `deleted_at` set to None.

**Setup:**
- Create an entity that inherits SoftDeleteMixin
- Flush to database

**Input:**
- Standard entity creation

**Expected Output:**
- `deleted_at` is None

---

#### Test 1.5: SoftDeleteMixin sets deleted_at on soft delete

**Plan Reference:** B5 — SoftDeleteMixin sets `deleted_at` on soft delete
**Complexity:** Low — set field and check value

**Description:** Setting `deleted_at` to current time marks the entity as deleted.

**Setup:**
- Create entity, flush

**Input:**
- Set `deleted_at` to `datetime.now(UTC)`

**Expected Output:**
- `deleted_at` is a `datetime`, not None

---

### Module: `scripts/models/agent.py`

**Test file**: `tests/unit/models/test_agent.py`

#### Test 2.1: Create Agent with required fields

**Plan Reference:** B6 — Agent creation with required fields, UUID pk
**Complexity:** Low — single entity creation and field check

**Description:** Creating an Agent with name and status persists it with a UUID primary key.

**Setup:**
- Create Agent(name="test-agent", status="draft")
- Flush to database

**Input:**
- name="test-agent", status="draft"

**Expected Output:**
- Agent persisted with UUID `id`
- `name` equals "test-agent"
- `status` equals "draft"

---

#### Test 2.2: Agent name unique constraint

**Plan Reference:** B7 — Agent name unique constraint
**Complexity:** Low — two inserts, expect error on second

**Description:** Inserting two Agents with the same name raises IntegrityError.

**Setup:**
- Create Agent(name="duplicate")
- Flush to database

**Input:**
- Create second Agent(name="duplicate")
- Flush

**Expected Output:**
- IntegrityError raised on second insert

---

#### Test 2.3: Agent optional fields default to None

**Plan Reference:** B8 — Agent optional fields default to None
**Complexity:** Low — check nullable fields

**Description:** Creating an Agent without description or graph_id leaves them as None.

**Setup:**
- Create Agent with only required fields (name, status)
- Flush to database

**Input:**
- No description, no graph_id provided

**Expected Output:**
- `description` is None
- `graph_id` is None

---

#### Test 2.4: Agent-Graph one-to-one relationship

**Plan Reference:** B9 — Agent-Graph one-to-one relationship
**Complexity:** Medium — requires creating two linked entities and checking bidirectional navigation

**Description:** Linking an Agent and Graph via foreign key enables bidirectional navigation.

**Setup:**
- Create Agent, create Graph with agent_id referencing the Agent
- Flush to database

**Input:**
- Navigate `agent.graph` and `graph.agent`

**Expected Output:**
- `agent.graph` returns the Graph
- `graph.agent` returns the Agent

---

### Module: `scripts/models/graph.py`

**Test file**: `tests/unit/models/test_graph.py`

#### Test 3.1: Create Graph with required fields

**Plan Reference:** B10 — Graph creation with required fields, UUID pk
**Complexity:** Low — single entity creation

**Description:** Creating a Graph with name and valid agent_id persists it with a UUID primary key.

**Setup:**
- Create Agent (prerequisite for FK)
- Create Graph(name="flow", agent_id=agent.id)
- Flush to database

**Input:**
- name="flow", agent_id=valid UUID

**Expected Output:**
- Graph persisted with UUID `id`

---

#### Test 3.2: Graph requires valid agent_id

**Plan Reference:** B11 — Graph requires valid agent_id (FK constraint)
**Complexity:** Low — single insert with invalid FK

**Description:** Creating a Graph with a non-existent agent_id raises IntegrityError.

**Setup:**
- No Agent created

**Input:**
- Create Graph with agent_id=random UUID

**Expected Output:**
- IntegrityError (foreign key violation)

---

#### Test 3.3: Create Node with required fields

**Plan Reference:** B12 — Node creation with required fields, UUID pk
**Complexity:** Low — single entity creation

**Description:** Creating a Node with graph_id, name, node_type, and configuration persists it with a UUID primary key.

**Setup:**
- Create Agent, Graph (prerequisites for FK chain)
- Create Node(graph_id=graph.id, name="start", node_type="entry", configuration={})
- Flush

**Input:**
- Required fields provided

**Expected Output:**
- Node persisted with UUID `id`

---

#### Test 3.4: Node requires valid graph_id

**Plan Reference:** B13 — Node requires valid graph_id (FK constraint)
**Complexity:** Low — single insert with invalid FK

**Description:** Creating a Node with a non-existent graph_id raises IntegrityError.

**Setup:**
- No Graph created

**Input:**
- Create Node with graph_id=random UUID

**Expected Output:**
- IntegrityError

---

#### Test 3.5: Node configuration stores JSONB data

**Plan Reference:** B14 — Node configuration stores JSONB data
**Complexity:** Low — round-trip check on JSONB column

**Description:** A dict stored in Node.configuration survives a round-trip to the database.

**Setup:**
- Create Node with configuration={"model": "gpt-4", "temperature": 0.7}
- Flush, expire, reload

**Input:**
- Nested dict with string and float values

**Expected Output:**
- Retrieved `node.configuration` equals {"model": "gpt-4", "temperature": 0.7}

---

#### Test 3.6: Create Edge with required fields

**Plan Reference:** B15 — Edge creation with required fields, UUID pk
**Complexity:** Medium — requires Agent, Graph, and two Nodes as FK prerequisites

**Description:** Creating an Edge with graph_id, source_node_id, target_node_id, and edge_type persists it with a UUID primary key.

**Setup:**
- Create Agent, Graph, two Nodes
- Create Edge(graph_id=graph.id, source_node_id=node1.id, target_node_id=node2.id, edge_type="unconditional")
- Flush

**Input:**
- Required fields with valid FKs

**Expected Output:**
- Edge persisted with UUID `id`

---

#### Test 3.7: Edge requires valid source and target node IDs

**Plan Reference:** B16 — Edge requires valid source/target node IDs (FK constraint)
**Complexity:** Low — single insert with invalid FK

**Description:** Creating an Edge with a non-existent source_node_id raises IntegrityError.

**Setup:**
- Create Agent, Graph (but no Nodes)

**Input:**
- Create Edge with source_node_id=random UUID

**Expected Output:**
- IntegrityError

---

#### Test 3.8: Edge conditional type stores condition string

**Plan Reference:** B17 — Edge conditional type stores condition string
**Complexity:** Medium — requires full FK chain setup

**Description:** An Edge with edge_type="conditional" stores and retrieves its condition string.

**Setup:**
- Create Agent, Graph, two Nodes
- Create Edge(edge_type="conditional", condition="state.intent == 'greeting'")
- Flush, expire, reload

**Input:**
- condition string value

**Expected Output:**
- Retrieved `edge.condition` equals "state.intent == 'greeting'"

---

#### Test 3.9: Graph-Node one-to-many relationship

**Plan Reference:** B18 — Graph-Node one-to-many relationship
**Complexity:** Medium — two child entities, relationship navigation

**Description:** A Graph with two Nodes returns both via the `nodes` relationship.

**Setup:**
- Create Agent, Graph, two Nodes linked to Graph
- Flush

**Input:**
- Navigate `graph.nodes`

**Expected Output:**
- `graph.nodes` returns both Nodes

---

#### Test 3.10: Graph-Edge one-to-many relationship

**Plan Reference:** B19 — Graph-Edge one-to-many relationship
**Complexity:** Medium — requires Nodes as prerequisites, two Edges

**Description:** A Graph with two Edges returns both via the `edges` relationship.

**Setup:**
- Create Agent, Graph, three Nodes, two Edges linked to Graph
- Flush

**Input:**
- Navigate `graph.edges`

**Expected Output:**
- `graph.edges` returns both Edges

---

#### Test 3.11: Node position fields are optional

**Plan Reference:** B20 — Node position fields optional (default None)
**Complexity:** Low — check nullable fields

**Description:** Creating a Node without position_x and position_y leaves them as None.

**Setup:**
- Create Node with only required fields
- Flush

**Input:**
- No position_x, no position_y provided

**Expected Output:**
- `position_x` is None
- `position_y` is None

---

### Module: `scripts/models/prompt.py`

**Test file**: `tests/unit/models/test_prompt.py`

#### Test 4.1: Create Prompt with required fields

**Plan Reference:** B21 — Prompt creation with required fields, UUID pk
**Complexity:** Low — single entity creation

**Description:** Creating a Prompt with agent_id, name, content, variables, version, and is_active persists it with a UUID primary key.

**Setup:**
- Create Agent (prerequisite for FK)
- Create Prompt(agent_id=agent.id, name="system", content="You are...", variables=[], version=1, is_active=True)
- Flush

**Input:**
- All required fields provided

**Expected Output:**
- Prompt persisted with UUID `id`

---

#### Test 4.2: Prompt variables stores list of strings

**Plan Reference:** B22 — Prompt variables stores list of strings as JSONB
**Complexity:** Low — JSONB round-trip check

**Description:** A list of strings stored in Prompt.variables survives a round-trip to the database.

**Setup:**
- Create Prompt with variables=["name", "context"]
- Flush, expire, reload

**Input:**
- variables=["name", "context"]

**Expected Output:**
- Retrieved `prompt.variables` equals ["name", "context"]

---

#### Test 4.3: Prompt requires valid agent_id

**Plan Reference:** B23 — Prompt requires valid agent_id (FK constraint)
**Complexity:** Low — single insert with invalid FK

**Description:** Creating a Prompt with a non-existent agent_id raises IntegrityError.

**Setup:**
- No Agent created

**Input:**
- Create Prompt with agent_id=random UUID

**Expected Output:**
- IntegrityError

---

#### Test 4.4: Prompt with empty variables list

**Plan Reference:** B24 — Prompt with empty variables list
**Complexity:** Low — boundary condition on JSONB column

**Description:** A Prompt with an empty variables list persists and retrieves correctly.

**Setup:**
- Create Prompt with variables=[]
- Flush, expire, reload

**Input:**
- variables=[]

**Expected Output:**
- Retrieved `prompt.variables` equals []

---

### Module: `scripts/models/knowledge.py`

**Test file**: `tests/unit/models/test_knowledge.py`

#### Test 5.1: Create KnowledgeBase with required fields

**Plan Reference:** B25 — KnowledgeBase creation with required fields, UUID pk
**Complexity:** Low — single entity creation

**Description:** Creating a KnowledgeBase with agent_id and name persists it with a UUID primary key.

**Setup:**
- Create Agent (prerequisite for FK)
- Create KnowledgeBase(agent_id=agent.id, name="docs")
- Flush

**Input:**
- agent_id=valid UUID, name="docs"

**Expected Output:**
- KnowledgeBase persisted with UUID `id`

---

#### Test 5.2: Create Document with required fields

**Plan Reference:** B26 — Document creation with required fields, UUID pk
**Complexity:** Low — single entity creation

**Description:** Creating a Document with knowledge_base_id, name, source, and status persists it with a UUID primary key.

**Setup:**
- Create Agent, KnowledgeBase (FK chain)
- Create Document(knowledge_base_id=kb.id, name="readme.md", source="/path/readme.md", status="pending")
- Flush

**Input:**
- Required fields provided

**Expected Output:**
- Document persisted with UUID `id`

---

#### Test 5.3: Create DocumentChunk with embedding

**Plan Reference:** B27 — DocumentChunk creation with embedding (768-dim vector)
**Complexity:** Medium — requires pgvector column and 768-dimension vector data

**Description:** Creating a DocumentChunk with a 768-dimension embedding vector persists and retrieves it correctly.

**Setup:**
- Create Agent, KnowledgeBase, Document (FK chain)
- Create DocumentChunk(document_id=doc.id, content="chunk text", embedding=768-dim vector, chunk_index=0)
- Flush, expire, reload

**Input:**
- embedding = list of 768 floats

**Expected Output:**
- DocumentChunk persisted
- Retrieved embedding has 768 dimensions

---

#### Test 5.4: DocumentChunk with null embedding

**Plan Reference:** B28 — DocumentChunk with null embedding
**Complexity:** Low — nullable column check

**Description:** Creating a DocumentChunk with embedding=None persists correctly.

**Setup:**
- Create Agent, KnowledgeBase, Document (FK chain)
- Create DocumentChunk(document_id=doc.id, content="chunk text", embedding=None, chunk_index=0)
- Flush

**Input:**
- embedding=None

**Expected Output:**
- DocumentChunk persisted
- `embedding` is None

---

#### Test 5.5: KnowledgeBase-Document one-to-many relationship

**Plan Reference:** B29 — KnowledgeBase-Document one-to-many relationship
**Complexity:** Medium — two child entities, relationship navigation

**Description:** A KnowledgeBase with two Documents returns both via the `documents` relationship.

**Setup:**
- Create Agent, KnowledgeBase, two Documents linked to KnowledgeBase
- Flush

**Input:**
- Navigate `knowledge_base.documents`

**Expected Output:**
- `knowledge_base.documents` returns both Documents

---

#### Test 5.6: Document-DocumentChunk one-to-many relationship

**Plan Reference:** B30 — Document-DocumentChunk one-to-many relationship
**Complexity:** Medium — three child entities, ordering check

**Description:** A Document with three DocumentChunks returns all three, ordered by chunk_index.

**Setup:**
- Create Agent, KnowledgeBase, Document, three DocumentChunks with chunk_index 0, 1, 2
- Flush

**Input:**
- Navigate `document.chunks`

**Expected Output:**
- `document.chunks` returns all three
- Ordered by chunk_index

---

#### Test 5.7: Document requires valid knowledge_base_id

**Plan Reference:** B31 — Document requires valid knowledge_base_id (FK constraint)
**Complexity:** Low — single insert with invalid FK

**Description:** Creating a Document with a non-existent knowledge_base_id raises IntegrityError.

**Setup:**
- No KnowledgeBase created

**Input:**
- Create Document with knowledge_base_id=random UUID

**Expected Output:**
- IntegrityError

---

### Module: `scripts/models/testing.py`

**Test file**: `tests/unit/models/test_testing.py`

#### Test 6.1: Create TestSet with required fields

**Plan Reference:** B32 — TestSet creation with required fields, UUID pk
**Complexity:** Low — single entity creation

**Description:** Creating a TestSet with agent_id and name persists it with a UUID primary key.

**Setup:**
- Create Agent (prerequisite for FK)
- Create TestSet(agent_id=agent.id, name="smoke tests")
- Flush

**Input:**
- agent_id=valid UUID, name="smoke tests"

**Expected Output:**
- TestSet persisted with UUID `id`

---

#### Test 6.2: Create TestCase with turns as JSONB

**Plan Reference:** B33 — TestCase creation with turns as JSONB
**Complexity:** Low — JSONB round-trip check

**Description:** A list of dicts stored in TestCase.turns survives a round-trip to the database.

**Setup:**
- Create Agent, TestSet (FK chain)
- Create TestCase(test_set_id=ts.id, name="greeting flow", turns=[{"role": "user", "content": "hello"}])
- Flush, expire, reload

**Input:**
- turns=[{"role": "user", "content": "hello"}]

**Expected Output:**
- Retrieved `test_case.turns` equals [{"role": "user", "content": "hello"}]

---

#### Test 6.3: Create TestRun with required fields

**Plan Reference:** B34 — TestRun creation with required fields, nullable timestamps
**Complexity:** Low — single entity creation, nullable field check

**Description:** Creating a TestRun with test_set_id, agent_id, and status persists it with nullable timestamps.

**Setup:**
- Create Agent, TestSet (FK chain)
- Create TestRun(test_set_id=ts.id, agent_id=agent.id, status="pending")
- Flush

**Input:**
- Required fields, no started_at or completed_at

**Expected Output:**
- TestRun persisted with UUID `id`
- `started_at` is None
- `completed_at` is None

---

#### Test 6.4: Create TestResult with scores and transcript

**Plan Reference:** B35 — TestResult creation with scores and transcript as JSONB
**Complexity:** Medium — requires full FK chain (Agent, TestSet, TestCase, TestRun)

**Description:** JSONB columns scores and transcript survive a round-trip to the database.

**Setup:**
- Create Agent, TestSet, TestCase, TestRun (FK chain)
- Create TestResult(test_run_id=run.id, test_case_id=case.id, status="passed", scores={"accuracy": 0.95}, transcript=[{"role": "assistant", "content": "Hi"}])
- Flush, expire, reload

**Input:**
- scores={"accuracy": 0.95}, transcript=[{"role": "assistant", "content": "Hi"}]

**Expected Output:**
- Retrieved `scores` equals {"accuracy": 0.95}
- Retrieved `transcript` equals [{"role": "assistant", "content": "Hi"}]

---

#### Test 6.5: TestSet-TestCase one-to-many relationship

**Plan Reference:** B36 — TestSet-TestCase one-to-many relationship
**Complexity:** Medium — two child entities, relationship navigation

**Description:** A TestSet with two TestCases returns both via the `test_cases` relationship.

**Setup:**
- Create Agent, TestSet, two TestCases linked to TestSet
- Flush

**Input:**
- Navigate `test_set.test_cases`

**Expected Output:**
- `test_set.test_cases` returns both TestCases

---

#### Test 6.6: TestRun-TestResult one-to-many relationship

**Plan Reference:** B37 — TestRun-TestResult one-to-many relationship
**Complexity:** Medium — requires full FK chain, two child entities

**Description:** A TestRun with two TestResults returns both via the `results` relationship.

**Setup:**
- Create Agent, TestSet, two TestCases, TestRun, two TestResults
- Flush

**Input:**
- Navigate `test_run.results`

**Expected Output:**
- `test_run.results` returns both TestResults

---

#### Test 6.7: TestCase with empty turns list

**Plan Reference:** B38 — TestCase with empty turns list
**Complexity:** Low — boundary condition on JSONB column

**Description:** A TestCase with an empty turns list persists and retrieves correctly.

**Setup:**
- Create Agent, TestSet (FK chain)
- Create TestCase(test_set_id=ts.id, name="empty", turns=[])
- Flush, expire, reload

**Input:**
- turns=[]

**Expected Output:**
- Retrieved `test_case.turns` equals []

---

### Module: `scripts/storage/database.py`

**Test file**: `tests/unit/storage/test_database.py`

#### Test 7.1: get_engine returns a valid SQLAlchemy Engine

**Plan Reference:** B39 — Engine factory returns valid SQLAlchemy Engine
**Complexity:** Low — call factory, check return type

**Description:** Calling `get_engine` with a test database URL returns a connected SQLAlchemy Engine.

**Setup:**
- Test database URL available from fixture

**Input:**
- Call `get_engine(url=test_database_url)`

**Expected Output:**
- Returns a SQLAlchemy `Engine` instance
- Engine connects to PostgreSQL (connection test succeeds)

---

#### Test 7.2: Session factory creates a session bound to the engine

**Plan Reference:** B40 — Session factory creates session bound to engine
**Complexity:** Low — call factory, check session state

**Description:** Calling `get_session_factory` returns a sessionmaker that produces active sessions bound to the engine.

**Setup:**
- Create engine from test database URL

**Input:**
- Call `get_session_factory(engine)`, then create a session

**Expected Output:**
- Session is active
- Session is bound to the engine

---

#### Test 7.3: Engine factory reads DATABASE_URL from environment

**Plan Reference:** B41 — Engine factory reads DATABASE_URL from environment
**Complexity:** Low — set env var, call factory without explicit URL

**Description:** When no URL argument is provided, `get_engine` reads `DATABASE_URL` from the environment.

**Setup:**
- Set `DATABASE_URL` environment variable to test database URL

**Input:**
- Call `get_engine()` with no arguments

**Expected Output:**
- Engine uses the URL from `DATABASE_URL` env var

---

### Module: `scripts/storage/repositories/`

**Test file**: `tests/unit/storage/repositories/test_agent.py`

Tests 8.1–8.11 use AgentRepository as the exemplar for shared base CRUD behaviour. The same patterns apply to all repository classes.

#### Test 8.1: create persists entity and returns it

**Plan Reference:** B42 — Repository create persists entity and returns it
**Complexity:** Low — single create call, check return

**Description:** `agent_repo.create(name="agent-1", status="draft")` persists the Agent and returns it with a UUID id.

**Setup:**
- AgentRepository with test session

**Input:**
- `agent_repo.create(name="agent-1", status="draft")`

**Expected Output:**
- Returned Agent has UUID `id`
- `name` equals "agent-1"

---

#### Test 8.2: get_by_id returns the entity

**Plan Reference:** B43 — Repository get_by_id returns entity
**Complexity:** Low — create then fetch

**Description:** `agent_repo.get_by_id(agent.id)` returns the same Agent.

**Setup:**
- Create agent via repository

**Input:**
- `agent_repo.get_by_id(agent.id)`

**Expected Output:**
- Returns the Agent with matching id

---

#### Test 8.3: get_by_id returns None for non-existent ID

**Plan Reference:** B44 — Repository get_by_id returns None for non-existent ID
**Complexity:** Low — fetch with random UUID

**Description:** Fetching a non-existent UUID returns None.

**Setup:**
- AgentRepository with test session (no agents created)

**Input:**
- `agent_repo.get_by_id(uuid4())`

**Expected Output:**
- Returns None

---

#### Test 8.4: get_by_id excludes soft-deleted records by default

**Plan Reference:** B45 — Repository get_by_id excludes soft-deleted records by default
**Complexity:** Medium — create, soft-delete, then fetch

**Description:** A soft-deleted agent is invisible to default `get_by_id`.

**Setup:**
- Create agent, soft-delete via repository

**Input:**
- `agent_repo.get_by_id(agent.id)`

**Expected Output:**
- Returns None

---

#### Test 8.5: get_by_id includes soft-deleted records with include_deleted=True

**Plan Reference:** B46 — Repository get_by_id includes soft-deleted with include_deleted=True
**Complexity:** Medium — create, soft-delete, fetch with flag

**Description:** Passing `include_deleted=True` returns the soft-deleted agent.

**Setup:**
- Create agent, soft-delete via repository

**Input:**
- `agent_repo.get_by_id(agent.id, include_deleted=True)`

**Expected Output:**
- Returns the Agent
- `deleted_at` is not None

---

#### Test 8.6: list returns all active entities

**Plan Reference:** B47 — Repository list returns all active entities
**Complexity:** Medium — multiple creates, one soft-delete, count check

**Description:** `list()` returns only non-deleted agents.

**Setup:**
- Create 3 agents, soft-delete 1

**Input:**
- `agent_repo.list()`

**Expected Output:**
- Returns 2 agents

---

#### Test 8.7: list supports limit and offset

**Plan Reference:** B48 — Repository list supports limit and offset
**Complexity:** Medium — multiple creates, pagination check

**Description:** `list(limit=2, offset=1)` returns the correct page of results.

**Setup:**
- Create 5 agents

**Input:**
- `agent_repo.list(limit=2, offset=1)`

**Expected Output:**
- Returns 2 agents (agents 2 and 3)

---

#### Test 8.8: update modifies entity fields

**Plan Reference:** B49 — Repository update modifies entity fields
**Complexity:** Medium — create, update, verify change and timestamp

**Description:** `agent_repo.update(agent.id, name="renamed")` changes the name and updates `updated_at`.

**Setup:**
- Create agent, record original `updated_at`

**Input:**
- `agent_repo.update(agent.id, name="renamed")`

**Expected Output:**
- `agent.name` equals "renamed"
- `updated_at` changed from original

---

#### Test 8.9: soft_delete sets deleted_at

**Plan Reference:** B50 — Repository soft_delete sets deleted_at
**Complexity:** Low — create, soft-delete, check field

**Description:** `agent_repo.soft_delete(agent.id)` sets `deleted_at` to a datetime.

**Setup:**
- Create agent

**Input:**
- `agent_repo.soft_delete(agent.id)`

**Expected Output:**
- `agent.deleted_at` is not None

---

#### Test 8.10: soft_delete on already-deleted entity is idempotent

**Plan Reference:** B51 — Repository soft_delete idempotent on already-deleted entity
**Complexity:** Medium — soft-delete twice, verify no error and timestamp unchanged

**Description:** Calling `soft_delete` twice raises no error and leaves `deleted_at` unchanged.

**Setup:**
- Create agent, soft-delete, record `deleted_at`

**Input:**
- `agent_repo.soft_delete(agent.id)` (second call)

**Expected Output:**
- No error raised
- `deleted_at` unchanged after second call

---

#### Test 8.11: create raises error for duplicate agent name

**Plan Reference:** B52 — Repository create raises domain error for duplicate name
**Complexity:** Medium — two creates, expect domain-specific exception

**Description:** Creating two agents with the same name raises `DuplicateEntityError`, not raw `IntegrityError`.

**Setup:**
- Create agent with name="unique"

**Input:**
- `agent_repo.create(name="unique", status="draft")` (second call)

**Expected Output:**
- Raises `DuplicateEntityError`

---

**Test file**: `tests/unit/storage/repositories/test_graph.py`

#### Test 8.12: GraphRepository — soft-deleting Agent does not cascade to Graph

**Plan Reference:** B53 — Soft-deleting Agent does not cascade to Graph
**Complexity:** Medium — create Agent+Graph, soft-delete Agent, verify Graph accessible

**Description:** Soft-deleting an Agent leaves its Graph accessible via direct query.

**Setup:**
- Create Agent with linked Graph via repositories

**Input:**
- Soft-delete the Agent
- Query Graph directly by id

**Expected Output:**
- Graph still accessible (not deleted)

---

**Test file**: `tests/unit/storage/repositories/test_prompt.py`

#### Test 8.13: PromptRepository — list active prompts for agent

**Plan Reference:** B54 — PromptRepository list active prompts for agent
**Complexity:** Medium — multiple prompt versions, filter by is_active

**Description:** `prompt_repo.list_active(agent_id, name)` returns only prompts with `is_active=True`.

**Setup:**
- Create Agent
- Create 3 Prompt versions for same agent+name: version 1 (is_active=False), version 2 (is_active=False), version 3 (is_active=True)

**Input:**
- `prompt_repo.list_active(agent_id=agent.id, name="system")`

**Expected Output:**
- Returns 1 prompt (version 3)

---

**Test file**: `tests/unit/storage/repositories/test_knowledge.py`

#### Test 8.14: DocumentChunkRepository — bulk create

**Plan Reference:** B55 — DocumentChunkRepository bulk create
**Complexity:** Medium — multiple entities in single operation

**Description:** `chunk_repo.bulk_create([chunk1, chunk2, chunk3])` persists all three chunks.

**Setup:**
- Create Agent, KnowledgeBase, Document (FK chain)
- Prepare 3 DocumentChunk dicts

**Input:**
- `chunk_repo.bulk_create([chunk1, chunk2, chunk3])`

**Expected Output:**
- All 3 chunks persisted in database

---

**Test file**: `tests/unit/storage/repositories/test_testing.py`

#### Test 8.15: TestingRepository — CRUD operations

**Plan Reference:** B42–B51 — Shared CRUD behaviour applied to TestingRepository
**Complexity:** Medium — verifies base CRUD works for TestSet entity

**Description:** TestingRepository inherits base CRUD. Verify create and get_by_id work for TestSet.

**Setup:**
- Create Agent (FK prerequisite)
- TestingRepository with test session

**Input:**
- `testing_repo.create(agent_id=agent.id, name="regression")`
- `testing_repo.get_by_id(test_set.id)`

**Expected Output:**
- TestSet persisted with UUID `id`
- get_by_id returns the same TestSet

---

## Integration Test Scenarios

### Module: `scripts/storage/migrations/`

**Test file**: `tests/integration/test_migrations.py`

#### Test 9.1: Upgrade creates all tables

**Plan Reference:** B56 — Alembic upgrade creates all tables
**Complexity:** High — runs Alembic against empty database, inspects schema

**Description:** Running `alembic upgrade head` on an empty database creates all 12 entity tables with correct columns.

**Setup:**
- Empty test database with pgvector extension enabled
- Alembic configuration pointing to test database

**Input:**
- Run `alembic upgrade head`

**Expected Output:**
- All 12 tables exist: agents, graphs, nodes, edges, prompts, knowledge_bases, documents, document_chunks, test_sets, test_cases, test_runs, test_results
- Tables have correct columns (verified via SQLAlchemy inspect)

---

#### Test 9.2: Downgrade drops all tables

**Plan Reference:** B57 — Alembic downgrade drops all tables
**Complexity:** High — runs upgrade then downgrade, verifies clean removal

**Description:** Running `alembic downgrade base` after a full upgrade removes all tables.

**Setup:**
- Run `alembic upgrade head` first

**Input:**
- Run `alembic downgrade base`

**Expected Output:**
- All 12 entity tables removed
- No tables remain (excluding system tables)

---

## Coverage Matrix

| Behaviour | Scenarios | Complexity | Status |
|-----------|-----------|------------|--------|
| B1 | T1.1 | 1 Low | Covered |
| B2 | T1.2 | 1 Low | Covered |
| B3 | T1.3 | 1 Medium | Covered |
| B4 | T1.4 | 1 Low | Covered |
| B5 | T1.5 | 1 Low | Covered |
| B6 | T2.1 | 1 Low | Covered |
| B7 | T2.2 | 1 Low | Covered |
| B8 | T2.3 | 1 Low | Covered |
| B9 | T2.4 | 1 Medium | Covered |
| B10 | T3.1 | 1 Low | Covered |
| B11 | T3.2 | 1 Low | Covered |
| B12 | T3.3 | 1 Low | Covered |
| B13 | T3.4 | 1 Low | Covered |
| B14 | T3.5 | 1 Low | Covered |
| B15 | T3.6 | 1 Medium | Covered |
| B16 | T3.7 | 1 Low | Covered |
| B17 | T3.8 | 1 Medium | Covered |
| B18 | T3.9 | 1 Medium | Covered |
| B19 | T3.10 | 1 Medium | Covered |
| B20 | T3.11 | 1 Low | Covered |
| B21 | T4.1 | 1 Low | Covered |
| B22 | T4.2 | 1 Low | Covered |
| B23 | T4.3 | 1 Low | Covered |
| B24 | T4.4 | 1 Low | Covered |
| B25 | T5.1 | 1 Low | Covered |
| B26 | T5.2 | 1 Low | Covered |
| B27 | T5.3 | 1 Medium | Covered |
| B28 | T5.4 | 1 Low | Covered |
| B29 | T5.5 | 1 Medium | Covered |
| B30 | T5.6 | 1 Medium | Covered |
| B31 | T5.7 | 1 Low | Covered |
| B32 | T6.1 | 1 Low | Covered |
| B33 | T6.2 | 1 Low | Covered |
| B34 | T6.3 | 1 Low | Covered |
| B35 | T6.4 | 1 Medium | Covered |
| B36 | T6.5 | 1 Medium | Covered |
| B37 | T6.6 | 1 Medium | Covered |
| B38 | T6.7 | 1 Low | Covered |
| B39 | T7.1 | 1 Low | Covered |
| B40 | T7.2 | 1 Low | Covered |
| B41 | T7.3 | 1 Low | Covered |
| B42 | T8.1, T8.15 | 1 Low, 1 Medium | Covered |
| B43 | T8.2, T8.15 | 1 Low, 1 Medium | Covered |
| B44 | T8.3 | 1 Low | Covered |
| B45 | T8.4 | 1 Medium | Covered |
| B46 | T8.5 | 1 Medium | Covered |
| B47 | T8.6 | 1 Medium | Covered |
| B48 | T8.7 | 1 Medium | Covered |
| B49 | T8.8 | 1 Medium | Covered |
| B50 | T8.9 | 1 Low | Covered |
| B51 | T8.10 | 1 Medium | Covered |
| B52 | T8.11 | 1 Medium | Covered |
| B53 | T8.12 | 1 Medium | Covered |
| B54 | T8.13 | 1 Medium | Covered |
| B55 | T8.14 | 1 Medium | Covered |
| B56 | T9.1 | 1 High | Covered |
| B57 | T9.2 | 1 High | Covered |

**Complexity summary:** 26 Low, 25 Medium, 2 High

---

## Notes for Implementation

- **Test database:** pytest-postgresql provides a session-scoped PostgreSQL process. Fixtures in `tests/conftest.py` create the test database with pgvector enabled and run migrations.
- **Transaction isolation:** Each test function runs inside a rolled-back transaction via `db_session` fixture. No test data persists between tests.
- **Entity factories:** `tests/conftest.py` provides factory fixtures (`create_agent`, `create_graph`, etc.) that accept optional overrides for required fields. Factories handle FK chain creation.
- **pgvector test data:** Use `[0.1] * 768` as a simple 768-dimension test embedding vector.
- **Repository session injection:** All repository classes accept a `Session` as a constructor argument. Tests pass the `db_session` fixture directly.
- **Domain exceptions:** Repository tests for error translation (T8.11) assert on `DuplicateEntityError` from `scripts/storage/exceptions.py`, not raw `IntegrityError`.
