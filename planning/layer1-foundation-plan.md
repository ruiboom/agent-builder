# Layer 1: Foundation Planning Document

**Design doc**: `/planning/layer1-foundation-design.md`
**Status**: ✅ Completed

---

## Progress

- ✅ All 12 SQLAlchemy ORM models implemented with relationships and constraints
- ✅ TimestampMixin and SoftDeleteMixin applied to all entities
- ✅ UUID primary keys on all entities
- ✅ PostgreSQL database with pgvector extension, Alembic migrations
- ✅ Repository pattern with CRUD, soft-delete filtering, and domain exceptions
- ✅ 58 tests passing, coverage thresholds met
- ✅ ruff, mypy, black all clean

**Implementation complete.**

---

## 1. Objective

See layer1-foundation-design.md Section 1 (Problem Statement) and Section 2.1 (Goals).

Summary: Build the data foundation for all six agent builder modules — 12 domain entities as SQLAlchemy ORM models, PostgreSQL schema with Alembic migrations, and repository pattern for CRUD operations.

---

## 2. Scope

See layer1-foundation-design.md Section 2 (Goals & Non-Goals) for complete scope definition.

In Scope Summary:
- 12 domain entities as SQLAlchemy ORM models with relationships and constraints
- Shared model mixins (timestamps, soft delete) applied to all entities
- PostgreSQL database schema with Alembic migrations and pgvector support
- Repository classes with create, read, update, and soft-delete per entity group
- Project tooling setup (uv, pytest, ruff, mypy, black)
- UUID primary keys on all entities
- DocumentChunk embedding column with 768-dimension pgvector Vector

Out of Scope Summary:
- LangGraph execution engine (Layer 2)
- API routes and HTTP layer (Layer 2)
- Frontend (Layer 3/4)
- Document ingestion, chunking, and embedding (Layer 2)
- LLM calls (Layer 2)
- Test runner and evaluation engine (Layer 3)
- Vector similarity search queries (Layer 2)

---

## 3. Test Strategy Overview

Tests run against a real PostgreSQL database via pytest-postgresql. Each test gets a session-scoped database with pgvector enabled, and each test function runs inside a transaction that rolls back after the test. No mocking of the database layer.

**Test execution order** (dependencies first):

1. **Base/Mixins** — timestamp and soft-delete mixin behaviour
2. **Models** — entity creation, relationships, constraints (depends on base)
3. **Database** — engine creation, session factory (depends on models)
4. **Repositories** — CRUD operations per entity group (depends on database + models)
5. **Migrations** — Alembic upgrade/downgrade (depends on models)

### Module: Base Mixins (`scripts/models/base.py`)

**Test 1.1:** TimestampMixin sets created_at on insert
- Setup: Create an entity with TimestampMixin
- Expected: `created_at` is a datetime, not None

**Test 1.2:** TimestampMixin sets updated_at on insert
- Setup: Create an entity with TimestampMixin
- Expected: `updated_at` is a datetime, not None

**Test 1.3:** TimestampMixin updates updated_at on modification
- Setup: Create entity, modify a field, flush
- Expected: `updated_at` changes; `created_at` remains the same

**Test 1.4:** SoftDeleteMixin defaults deleted_at to None
- Setup: Create an entity with SoftDeleteMixin
- Expected: `deleted_at` is None

**Test 1.5:** SoftDeleteMixin sets deleted_at on soft delete
- Setup: Create entity, set `deleted_at` to current time
- Expected: `deleted_at` is a datetime, not None

### Module: Agent Model (`scripts/models/agent.py`)

**Test 2.1:** Create Agent with required fields
- Setup: Create Agent(name="test-agent", status="draft")
- Expected: Agent persisted with UUID primary key, name, status

**Test 2.2:** Agent name unique constraint
- Setup: Create two Agents with the same name
- Expected: IntegrityError raised on second insert

**Test 2.3:** Agent optional fields default to None
- Setup: Create Agent without description or graph_id
- Expected: description is None, graph_id is None

**Test 2.4:** Agent-Graph one-to-one relationship
- Setup: Create Agent and Graph, link via foreign key
- Expected: `agent.graph` returns the Graph; `graph.agent` returns the Agent

### Module: Graph Models (`scripts/models/graph.py`)

**Test 3.1:** Create Graph with required fields
- Setup: Create Graph(name="flow", agent_id=<valid UUID>)
- Expected: Graph persisted with UUID primary key

**Test 3.2:** Graph requires valid agent_id
- Setup: Create Graph with non-existent agent_id
- Expected: IntegrityError (foreign key violation)

**Test 3.3:** Create Node with required fields
- Setup: Create Node(graph_id=<valid>, name="start", node_type="entry", configuration={})
- Expected: Node persisted with UUID primary key

**Test 3.4:** Node requires valid graph_id
- Setup: Create Node with non-existent graph_id
- Expected: IntegrityError

**Test 3.5:** Node configuration stores JSONB data
- Setup: Create Node with configuration={"model": "gpt-4", "temperature": 0.7}
- Expected: Retrieved node.configuration matches the dict

**Test 3.6:** Create Edge with required fields
- Setup: Create Edge(graph_id=<valid>, source_node_id=<valid>, target_node_id=<valid>, edge_type="unconditional")
- Expected: Edge persisted with UUID primary key

**Test 3.7:** Edge requires valid source and target node IDs
- Setup: Create Edge with non-existent source_node_id
- Expected: IntegrityError

**Test 3.8:** Edge conditional type stores condition string
- Setup: Create Edge(edge_type="conditional", condition="state.intent == 'greeting'")
- Expected: Retrieved edge.condition matches the string

**Test 3.9:** Graph-Node one-to-many relationship
- Setup: Create Graph with two Nodes
- Expected: `graph.nodes` returns both Nodes

**Test 3.10:** Graph-Edge one-to-many relationship
- Setup: Create Graph with two Edges
- Expected: `graph.edges` returns both Edges

**Test 3.11:** Node position fields are optional
- Setup: Create Node without position_x, position_y
- Expected: Both default to None

### Module: Prompt Model (`scripts/models/prompt.py`)

**Test 4.1:** Create Prompt with required fields
- Setup: Create Prompt(agent_id=<valid>, name="system", content="You are...", variables=[], version=1, is_active=True)
- Expected: Prompt persisted with UUID primary key

**Test 4.2:** Prompt variables stores list of strings
- Setup: Create Prompt with variables=["name", "context"]
- Expected: Retrieved prompt.variables equals ["name", "context"]

**Test 4.3:** Prompt requires valid agent_id
- Setup: Create Prompt with non-existent agent_id
- Expected: IntegrityError

**Test 4.4:** Prompt with empty variables list
- Setup: Create Prompt with variables=[]
- Expected: Retrieved prompt.variables equals []

### Module: Knowledge Models (`scripts/models/knowledge.py`)

**Test 5.1:** Create KnowledgeBase with required fields
- Setup: Create KnowledgeBase(agent_id=<valid>, name="docs")
- Expected: KnowledgeBase persisted with UUID primary key

**Test 5.2:** Create Document with required fields
- Setup: Create Document(knowledge_base_id=<valid>, name="readme.md", source="/path/readme.md", status="pending")
- Expected: Document persisted with UUID primary key

**Test 5.3:** Create DocumentChunk with embedding
- Setup: Create DocumentChunk(document_id=<valid>, content="chunk text", embedding=<768-dim vector>, chunk_index=0)
- Expected: DocumentChunk persisted; retrieved embedding has 768 dimensions

**Test 5.4:** DocumentChunk with null embedding
- Setup: Create DocumentChunk with embedding=None
- Expected: DocumentChunk persisted; embedding is None

**Test 5.5:** KnowledgeBase-Document one-to-many relationship
- Setup: Create KnowledgeBase with two Documents
- Expected: `knowledge_base.documents` returns both

**Test 5.6:** Document-DocumentChunk one-to-many relationship
- Setup: Create Document with three DocumentChunks
- Expected: `document.chunks` returns all three, ordered by chunk_index

**Test 5.7:** Document requires valid knowledge_base_id
- Setup: Create Document with non-existent knowledge_base_id
- Expected: IntegrityError

### Module: Testing Models (`scripts/models/testing.py`)

**Test 6.1:** Create TestSet with required fields
- Setup: Create TestSet(agent_id=<valid>, name="smoke tests")
- Expected: TestSet persisted with UUID primary key

**Test 6.2:** Create TestCase with turns as JSONB
- Setup: Create TestCase(test_set_id=<valid>, name="greeting flow", turns=[{"role": "user", "content": "hello"}])
- Expected: Retrieved turns matches the list of dicts

**Test 6.3:** Create TestRun with required fields
- Setup: Create TestRun(test_set_id=<valid>, agent_id=<valid>, status="pending")
- Expected: TestRun persisted; started_at and completed_at are None

**Test 6.4:** Create TestResult with scores and transcript
- Setup: Create TestResult(test_run_id=<valid>, test_case_id=<valid>, status="passed", scores={"accuracy": 0.95}, transcript=[{"role": "assistant", "content": "Hi"}])
- Expected: Retrieved scores and transcript match the dicts

**Test 6.5:** TestSet-TestCase one-to-many relationship
- Setup: Create TestSet with two TestCases
- Expected: `test_set.test_cases` returns both

**Test 6.6:** TestRun-TestResult one-to-many relationship
- Setup: Create TestRun with two TestResults
- Expected: `test_run.results` returns both

**Test 6.7:** TestCase with empty turns list
- Setup: Create TestCase with turns=[]
- Expected: Retrieved turns equals []

### Module: Database (`scripts/storage/database.py`)

**Test 7.1:** create_engine returns a valid SQLAlchemy Engine
- Setup: Call engine factory with test database URL
- Expected: Engine connects to PostgreSQL

**Test 7.2:** Session factory creates a session bound to the engine
- Setup: Create session from factory
- Expected: Session is active and bound to the engine

**Test 7.3:** Session factory reads DATABASE_URL from environment
- Setup: Set DATABASE_URL env var, create engine
- Expected: Engine uses the configured URL

### Module: Repositories (`scripts/storage/repositories/`)

For each entity group (agent, graph, prompt, knowledge, testing), the repository provides create, get_by_id, list, update, and soft_delete. Tests below use AgentRepository as the exemplar; the same patterns apply to all repository classes.

**Test 8.1:** create persists entity and returns it
- Setup: `agent_repo.create(name="agent-1", status="draft")`
- Expected: Returned Agent has a UUID id, name="agent-1"

**Test 8.2:** get_by_id returns the entity
- Setup: Create agent, then `agent_repo.get_by_id(agent.id)`
- Expected: Returns the same Agent

**Test 8.3:** get_by_id returns None for non-existent ID
- Setup: `agent_repo.get_by_id(uuid4())`
- Expected: Returns None

**Test 8.4:** get_by_id excludes soft-deleted records by default
- Setup: Create agent, soft-delete it, then `agent_repo.get_by_id(agent.id)`
- Expected: Returns None

**Test 8.5:** get_by_id includes soft-deleted records with include_deleted=True
- Setup: Create agent, soft-delete it, then `agent_repo.get_by_id(agent.id, include_deleted=True)`
- Expected: Returns the agent with deleted_at set

**Test 8.6:** list returns all active entities
- Setup: Create 3 agents, soft-delete 1
- Expected: `agent_repo.list()` returns 2 agents

**Test 8.7:** list supports limit and offset
- Setup: Create 5 agents
- Expected: `agent_repo.list(limit=2, offset=1)` returns agents 2 and 3

**Test 8.8:** update modifies entity fields
- Setup: Create agent, then `agent_repo.update(agent.id, name="renamed")`
- Expected: Agent.name equals "renamed", updated_at changed

**Test 8.9:** soft_delete sets deleted_at
- Setup: Create agent, then `agent_repo.soft_delete(agent.id)`
- Expected: Agent.deleted_at is not None

**Test 8.10:** soft_delete on already-deleted entity is idempotent
- Setup: Create agent, soft-delete twice
- Expected: No error; deleted_at unchanged after second call

**Test 8.11:** create raises error for duplicate agent name
- Setup: Create two agents with the same name
- Expected: Raises a domain-specific duplicate error (not raw IntegrityError)

**Test 8.12:** GraphRepository cascade — soft-deleting Agent does not cascade to Graph
- Setup: Create Agent with Graph, soft-delete the Agent
- Expected: Graph still accessible via direct query

**Test 8.13:** PromptRepository — list active prompts for agent
- Setup: Create 3 prompt versions for same agent+name, one is_active=True
- Expected: Filtering by is_active returns 1 prompt

**Test 8.14:** DocumentChunkRepository — bulk create
- Setup: `chunk_repo.bulk_create([chunk1, chunk2, chunk3])`
- Expected: All 3 chunks persisted

### Module: Alembic Migrations

**Test 9.1:** Upgrade creates all tables
- Setup: Run `alembic upgrade head` on empty database
- Expected: All 12 entity tables exist with correct columns

**Test 9.2:** Downgrade drops all tables
- Setup: Run `alembic upgrade head`, then `alembic downgrade base`
- Expected: All tables removed

---

## 4. Implementation Approach

### 4.0 Decision References

| Decision | Category | Choice | Constraint | Reversibility |
|----------|----------|--------|------------|---------------|
| Database | Architectural | PostgreSQL + pgvector | All data access through repository pattern | Simple rollback |
| ORM | Data Model | SQLAlchemy ORM + Alembic | Models defined as SQLAlchemy declarative classes | Simple rollback |
| Dependencies | Architectural | uv | pyproject.toml as single source of truth | Simple rollback |
| Sync/Async | Architectural | Synchronous | No async/await in Layer 1 | Permanent, retrofit contained by repository pattern |

> Extracted from design document Section 3.2 Decision Cards. Each decision's "Affects" field maps to components described below.

### 4.1 Project Initialisation

uv initialises the project with `pyproject.toml` as the single configuration source. The `scripts/` package contains all production code. The `tests/` package mirrors the production structure.

Configuration files at project root:
- `pyproject.toml` — dependencies, tool configuration (pytest, ruff, mypy, black)
- `alembic.ini` — Alembic migration configuration, references DATABASE_URL
- `.env.example` — template for environment variables (DATABASE_URL)

### 4.2 Model Layer (`scripts/models/`)

**Declarative Base and Mixins (`base.py`):**

A single `Base` class inherits from SQLAlchemy's `DeclarativeBase`. Two mixins provide shared columns:

- `TimestampMixin` — `created_at` (server default `now()`, immutable) and `updated_at` (server default `now()`, updated on every flush via `onupdate`)
- `SoftDeleteMixin` — `deleted_at` (nullable datetime, None = active)

All entity models inherit from `Base` and both mixins.

**Entity Models (one file per domain group):**

- `agent.py` — Agent model. UUID pk, unique name, description (nullable), status string, optional graph_id FK. Relationship to Graph (one-to-one, `uselist=False`).
- `graph.py` — Graph, Node, and Edge models. Graph has agent_id FK with back-reference. Node has graph_id FK, name, node_type string, configuration (JSONB), position_x/y (nullable floats). Edge has graph_id FK, source_node_id FK, target_node_id FK, edge_type string, condition (nullable string).
- `prompt.py` — Prompt model. agent_id FK, name, content (text), variables (JSONB list), version (integer), is_active (boolean). Composite index on (agent_id, name, version).
- `knowledge.py` — KnowledgeBase, Document, DocumentChunk models. KnowledgeBase has agent_id FK, name. Document has knowledge_base_id FK, name, source, status. DocumentChunk has document_id FK, content (text), embedding (pgvector Vector(768), nullable), chunk_index (integer).
- `testing.py` — TestSet, TestCase, TestRun, TestResult models. TestSet has agent_id FK, name. TestCase has test_set_id FK, name, turns (JSONB list). TestRun has test_set_id FK, agent_id FK, status, started_at/completed_at (nullable datetimes). TestResult has test_run_id FK, test_case_id FK, status, scores (JSONB), transcript (JSONB list).

Each file includes an `__init__.py`-level `__all__` export. The `scripts/models/__init__.py` re-exports all models for Alembic auto-detection.

**Indexes:**

- All foreign key columns get explicit indexes (PostgreSQL does not auto-index FKs)
- Agent.name gets a unique index
- Prompt gets a composite index on (agent_id, name, version)
- DocumentChunk gets an index on (document_id, chunk_index)

### 4.3 Storage Layer (`scripts/storage/`)

**Database Configuration (`database.py`):**

- `get_engine(url: str) -> Engine` — creates a SQLAlchemy Engine with the given URL. Defaults to `DATABASE_URL` environment variable.
- `get_session_factory(engine: Engine) -> sessionmaker` — returns a configured sessionmaker bound to the engine.

No connection pooling configuration beyond SQLAlchemy defaults. No retry logic.

**Repository Pattern (`repositories/`):**

One repository class per entity group. Each repository accepts a `Session` as a constructor argument (dependency injection for test isolation).

Base repository (`base.py`) provides shared CRUD methods:
- `create(**kwargs) -> Model` — construct and persist an entity
- `get_by_id(id: UUID, include_deleted: bool = False) -> Model | None` — fetch by primary key, filtered by soft delete
- `list(limit: int | None = None, offset: int | None = None, include_deleted: bool = False) -> list[Model]` — fetch all with pagination
- `update(id: UUID, **kwargs) -> Model` — modify fields on an existing entity
- `soft_delete(id: UUID) -> Model` — set deleted_at to now (idempotent)

Entity-specific repositories extend the base:
- `AgentRepository` — inherits base CRUD
- `GraphRepository` — inherits base CRUD for Graph, Node, Edge
- `PromptRepository` — adds `list_active(agent_id, name)` method
- `KnowledgeRepository` — adds `bulk_create_chunks(chunks)` method
- `TestingRepository` — inherits base CRUD for TestSet, TestCase, TestRun, TestResult

Repositories translate `IntegrityError` from the database into domain-specific exceptions (e.g., `DuplicateEntityError`, `ForeignKeyViolationError`) defined in `scripts/storage/exceptions.py`.

### 4.4 Alembic Migrations

Alembic configured with:
- `alembic.ini` at project root, `sqlalchemy.url` set to `DATABASE_URL` env var
- Migration scripts in `scripts/storage/migrations/`
- `env.py` imports all models from `scripts/models/__init__.py` for autogenerate detection
- Initial migration creates all 12 tables, indexes, constraints, and enables pgvector extension (`CREATE EXTENSION IF NOT EXISTS vector`)

### 4.5 Test Infrastructure

pytest-postgresql provides a session-scoped PostgreSQL process or connects to an existing server. Fixtures in `tests/conftest.py`:
- `db_engine` — session-scoped, creates test database with pgvector, runs migrations
- `db_session` — function-scoped, wraps each test in a transaction and rolls back after
- Factory fixtures for each entity (e.g., `create_agent`, `create_graph`) that accept optional overrides

---

## 5. Files Affected

### New Files

**Project root:**
- `/pyproject.toml` — Project metadata, dependencies, tool configuration (pytest, ruff, mypy, black)
- `/alembic.ini` — Alembic configuration, references DATABASE_URL environment variable
- `/.env.example` — Template for required environment variables

**Production code (`scripts/`):**
- `/scripts/__init__.py` — Package marker
- `/scripts/models/__init__.py` — Re-exports all model classes for Alembic autogenerate
- `/scripts/models/base.py` — DeclarativeBase, TimestampMixin, SoftDeleteMixin
- `/scripts/models/agent.py` — Agent model
- `/scripts/models/graph.py` — Graph, Node, Edge models
- `/scripts/models/prompt.py` — Prompt model
- `/scripts/models/knowledge.py` — KnowledgeBase, Document, DocumentChunk models
- `/scripts/models/testing.py` — TestSet, TestCase, TestRun, TestResult models
- `/scripts/storage/__init__.py` — Package marker
- `/scripts/storage/database.py` — get_engine(), get_session_factory()
- `/scripts/storage/exceptions.py` — DuplicateEntityError, ForeignKeyViolationError, EntityNotFoundError
- `/scripts/storage/repositories/__init__.py` — Package marker, re-exports repository classes
- `/scripts/storage/repositories/base.py` — BaseRepository with shared CRUD methods
- `/scripts/storage/repositories/agent.py` — AgentRepository
- `/scripts/storage/repositories/graph.py` — GraphRepository (Graph, Node, Edge)
- `/scripts/storage/repositories/prompt.py` — PromptRepository with list_active()
- `/scripts/storage/repositories/knowledge.py` — KnowledgeRepository with bulk_create_chunks()
- `/scripts/storage/repositories/testing.py` — TestingRepository (TestSet, TestCase, TestRun, TestResult)
- `/scripts/storage/migrations/env.py` — Alembic env imports all models
- `/scripts/storage/migrations/script.py.mako` — Alembic migration template
- `/scripts/storage/migrations/versions/` — Directory for migration scripts (initial migration auto-generated)

**Test code (`tests/`):**
- `/tests/__init__.py` — Package marker
- `/tests/conftest.py` — Session-scoped db_engine, function-scoped db_session, entity factory fixtures
- `/tests/unit/__init__.py` — Package marker
- `/tests/unit/models/__init__.py` — Package marker
- `/tests/unit/models/test_base.py` — Tests 1.1–1.5 (mixin behaviour)
- `/tests/unit/models/test_agent.py` — Tests 2.1–2.4 (Agent model)
- `/tests/unit/models/test_graph.py` — Tests 3.1–3.11 (Graph, Node, Edge models)
- `/tests/unit/models/test_prompt.py` — Tests 4.1–4.4 (Prompt model)
- `/tests/unit/models/test_knowledge.py` — Tests 5.1–5.7 (KnowledgeBase, Document, DocumentChunk)
- `/tests/unit/models/test_testing.py` — Tests 6.1–6.7 (TestSet, TestCase, TestRun, TestResult)
- `/tests/unit/storage/__init__.py` — Package marker
- `/tests/unit/storage/test_database.py` — Tests 7.1–7.3 (engine and session factory)
- `/tests/unit/storage/repositories/__init__.py` — Package marker
- `/tests/unit/storage/repositories/test_agent.py` — Tests 8.1–8.11 (AgentRepository CRUD)
- `/tests/unit/storage/repositories/test_graph.py` — Tests 8.12 + Graph/Node/Edge CRUD
- `/tests/unit/storage/repositories/test_prompt.py` — Tests 8.13 + Prompt CRUD
- `/tests/unit/storage/repositories/test_knowledge.py` — Tests 8.14 + Knowledge CRUD
- `/tests/unit/storage/repositories/test_testing.py` — Testing CRUD
- `/tests/integration/__init__.py` — Package marker
- `/tests/integration/test_migrations.py` — Tests 9.1–9.2 (Alembic upgrade/downgrade)

### Modified Files

None — greenfield project.

---

## 6. Dependencies

### Python Packages

**Runtime:**
- `sqlalchemy>=2.0` — ORM, declarative models, engine/session management. Needs adding.
- `alembic` — Database schema migrations. Needs adding.
- `psycopg2-binary` — PostgreSQL driver for SQLAlchemy. Needs adding.
- `pgvector` — SQLAlchemy column type for pgvector vectors. Needs adding.

**Development:**
- `pytest` — Test framework. Needs adding.
- `pytest-cov` — Coverage reporting. Needs adding.
- `pytest-postgresql` — PostgreSQL fixtures for pytest. Needs adding.
- `ruff` — Linting. Needs adding.
- `mypy` — Static type checking. Needs adding.
- `sqlalchemy[mypy]` — Mypy plugin for SQLAlchemy type checking. Needs adding (installed via sqlalchemy extras).
- `black` — Code formatting. Needs adding.

### Environment Variables

- `DATABASE_URL` — PostgreSQL connection string (e.g. `postgresql://user:pass@localhost:5432/ruiboom`). Required. No default.

### External Services

- **PostgreSQL 15+** — Running server, local or Docker. pgvector extension installed (`CREATE EXTENSION vector`).

---

## Completion Criteria

- [ ] All 12 domain entities exist as SQLAlchemy ORM models with correct relationships and foreign keys
- [ ] TimestampMixin applies created_at and updated_at to all entities
- [ ] SoftDeleteMixin applies deleted_at to all entities; default queries exclude deleted records
- [ ] UUID primary keys on all entities
- [ ] DocumentChunk embedding column uses pgvector Vector(768), nullable
- [ ] Alembic migration creates and drops the full schema without errors
- [ ] Repository classes provide create, get_by_id, list, update, and soft_delete for each entity group
- [ ] Repositories translate IntegrityError into domain-specific exceptions
- [ ] All 52 test scenarios passing
- [ ] pytest passes cleanly
- [ ] ruff check scripts/ tests/ passes cleanly
- [ ] mypy scripts/ tests/ passes cleanly
- [ ] black --check scripts/ tests/ passes cleanly
- [ ] Coverage meets thresholds: 90% lines, 90% functions, 70% branches

---

## 7. Execution Plan

> **Single source of truth:** `/deliver.md`
>
> Execute this plan using the delivery process defined in `/deliver.md`.
> All phase definitions, entry gates, exit gates, checklists, and complete outputs are defined there.

```
Phase 1: Test Manifest     → Human approval required
Phase 2: Red State         → Human review required
Phase 3: Green State       → Human review required
Phase 4: Refactor          → Human decision required
Phase 5: Documentation     → Human sign-off required
```

**Invocation:** "Run Phase [N]" or "Execute Phase [N]: [Name]"

**Before invoking any phase:** Read `/deliver.md` for the authoritative process.

---

## 8. Type Definitions

N/A — Python project uses SQLAlchemy ORM models as type definitions. No separate type definition files.

---

## 9. API Contracts

N/A — no HTTP layer or API endpoints in Layer 1.

---

## Phase Summary

See `/deliver.md` for the complete delivery phase summary table and all phase definitions.
