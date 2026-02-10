# Layer 1: Foundation Design Document

**Status**: ✅ Completed

---

## 1. Problem Statement

### 1.1 Current Situation

No tooling exists for building, managing, or testing LangGraph agents. Development relies on manual scripting, in-line prompts, and ad-hoc conversation testing. This creates a fragile, unrepeatable workflow that scales poorly as agent complexity grows.

**Evidence:**

- Agent graphs defined in raw Python scripts with no structural validation
- Prompts hard-coded inline with no versioning or rollback
- Testing limited to manual conversations with no scoring or regression tracking
- No shared data layer — each script manages its own state

### 1.2 Root Cause

LangGraph provides a graph execution engine but no management layer. Without structured domain models, persistence, and data access patterns, every feature built on top starts from scratch and duplicates foundational work.

---

## 2. Goals & Non-Goals

### 2.1 Goals

**Primary:**

1. Define all core domain entities as SQLAlchemy ORM models — agents, graphs, nodes, edges, prompts, knowledge bases, documents, document chunks, test sets, test cases, test runs, and test results
2. Create a PostgreSQL database schema with Alembic migrations covering all entities and relationships
3. Implement a repository pattern for data access with CRUD operations per entity

**Secondary:**

- Establish project tooling (uv, pytest, ruff, mypy, black) with clean passes
- Provide shared model mixins (timestamps, soft delete) to enforce consistency across all entities

### 2.2 Explicitly Out of Scope

- LangGraph execution engine
  - **Reason:** Deferred to Layer 2. Foundation provides the data structures; execution builds on them.
- API routes and HTTP layer
  - **Reason:** Deferred to Layer 2. No HTTP server needed for domain models and repositories.
- Frontend
  - **Reason:** Deferred to Layer 3/4. No user interface until backend services exist.
- Document ingestion, chunking, and embedding
  - **Reason:** Deferred to Layer 2. Layer 1 defines the DocumentChunk model with a vector column; Layer 2 populates it.
- LLM calls
  - **Reason:** Deferred to Layer 2. No execution logic in the foundation layer.
- Test runner and evaluation engine
  - **Reason:** Deferred to Layer 3. Layer 1 defines TestRun/TestResult models; Layer 3 executes them.
- Vector store queries (similarity search)
  - **Reason:** Deferred to Layer 2. pgvector extension installed; search operations built later.

### 2.3 Acceptance Criteria

- All 12 domain entities exist as SQLAlchemy ORM models with correct relationships and foreign keys
- Alembic migrations create and drop the full schema without errors
- Repository classes provide create, read, update, and soft-delete operations for each entity
- Soft delete filters deleted records from default queries
- UUID primary keys on all entities
- Timestamp mixin applies created_at and updated_at to all entities
- DocumentChunk model includes a pgvector Vector column
- pytest, ruff, mypy, and black pass cleanly
- Test coverage meets thresholds: 90% lines, 90% functions, 70% branches

---

## 3. Proposed Solution

### 3.1 Overview

Layer 1 builds the data foundation for all six modules of the agent builder. It defines 12 domain entities as SQLAlchemy ORM models mapped to a PostgreSQL database with pgvector support. Each entity group gets a repository class that encapsulates CRUD operations behind a consistent interface.

The architecture has two layers: models and storage. Models define the schema — entities, relationships, constraints, and mixins. Storage provides session management, engine configuration, and repository classes. No business logic, no execution, no HTTP — structure only.

uv manages dependencies. Alembic manages schema migrations. All code is synchronous. The repository pattern isolates database access so future layers can swap drivers or add async without touching domain logic.

### 3.2 Key Design Decisions

#### Decision 1: Database — PostgreSQL + pgvector

**Category:** Architectural
**Choice:** Single PostgreSQL database with pgvector extension
**Rationale:** Unified storage with foreign key integrity across relational and vector data. One migration system, one backup strategy. Moderate vector scale suffices for this project.

**Rejected:**

- SQLite + ChromaDB: No referential integrity between stores, single-writer limitation blocks async test execution in Layer 3
- PostgreSQL + Qdrant: Two servers, two client libraries — operational overhead for unneeded vector performance

**Plan Handoff:**

- **Affects:** Storage layer, all repositories
- **Constraint:** All data access through repository pattern
- **Reversibility:** Simple rollback

#### Decision 2: ORM — SQLAlchemy ORM + Alembic

**Category:** Data Model
**Choice:** SQLAlchemy ORM with Alembic migrations
**Rationale:** Deeply relational domain model (12 entities, many foreign keys) benefits from ORM mapping. Alembic auto-generates migrations from model diffs. The mypy SQLAlchemy plugin catches type errors at analysis time.

**Rejected:**

- SQLAlchemy Core: Same migration tooling but adds manual mapping boilerplate the ORM eliminates
- Raw SQL: No migration framework, no type safety on queries

**Plan Handoff:**

- **Affects:** Models and storage layers
- **Constraint:** Models defined as SQLAlchemy declarative classes
- **Reversibility:** Simple rollback

#### Decision 3: Dependencies — uv

**Category:** Architectural
**Choice:** uv for dependency management
**Rationale:** Fast resolution (10–100x over Poetry), Astral ecosystem alignment with ruff, standard PEP 621 pyproject.toml format.

**Rejected:**

- Poetry: Slower resolver, same file format — migration cost near zero
- pip + pyproject.toml: Multiple tools to coordinate, no built-in lock file

**Plan Handoff:**

- **Affects:** Project configuration
- **Constraint:** pyproject.toml as single source of truth
- **Reversibility:** Simple rollback

#### Decision 4: Sync/Async — Synchronous

**Category:** Architectural
**Choice:** Synchronous database and repository layer
**Rationale:** Layer 1 has no HTTP server and no concurrent I/O. Async adds test complexity (async fixtures, event loop management) for zero benefit at this stage. Repository pattern contains the retrofit surface if Layer 2 requires async.

**Rejected:**

- Async from start: YAGNI — adds complexity to every test for a benefit that materialises only in Layer 2
- Sync-then-adapter: Unnecessary indirection layer

**Plan Handoff:**

- **Affects:** All storage code
- **Constraint:** No async/await in Layer 1
- **Reversibility:** Permanent, retrofit surface contained by repository pattern

---

### 3.3 Architecture

**Components:**

| Component | Responsibility | Dependencies |
|---|---|---|
| `scripts/models/base.py` | Declarative base, shared mixins (timestamps, soft delete) | SQLAlchemy |
| `scripts/models/agent.py` | Agent and Graph models | base.py |
| `scripts/models/graph.py` | Node and Edge models | base.py |
| `scripts/models/prompt.py` | Prompt model (versioned) | base.py |
| `scripts/models/knowledge.py` | KnowledgeBase, Document, and DocumentChunk models | base.py, pgvector |
| `scripts/models/testing.py` | TestSet, TestCase, TestRun, and TestResult models | base.py |
| `scripts/storage/database.py` | Engine creation, session factory, connection management | SQLAlchemy, psycopg2 |
| `scripts/storage/repositories/` | Repository classes — one per entity group, CRUD operations | models layer, database.py |

**Data Flow:**

1. Application code calls a repository method (e.g., `agent_repo.create(...)`)
2. Repository opens a session via the session factory
3. Repository constructs and executes the ORM operation
4. SQLAlchemy translates to SQL and executes against PostgreSQL
5. Repository returns the domain model instance

**Integration Points:**

- PostgreSQL server
  - **Interface:** psycopg2 driver via SQLAlchemy engine
  - **Contract:** PostgreSQL 15+ with pgvector extension installed
- Alembic
  - **Interface:** Migration scripts auto-generated from model changes
  - **Contract:** Migrations run forward and backward without data loss

---

### 3.4 Data Model

**New Entities:**

```python
# Conceptual structure — implementation details in planning doc

class TimestampMixin:
    created_at: datetime  # Set on insert, immutable
    updated_at: datetime  # Set on insert and update

class SoftDeleteMixin:
    deleted_at: datetime | None  # None = active, set = soft-deleted

class Agent:
    id: UUID
    name: str  # Unique
    description: str | None
    status: str  # e.g., "draft", "active", "archived"
    graph_id: UUID | None  # FK → Graph (one-to-one)

class Graph:
    id: UUID
    name: str
    description: str | None
    agent_id: UUID  # FK → Agent

class Node:
    id: UUID
    graph_id: UUID  # FK → Graph
    name: str
    node_type: str  # "llm_call", "tool_call", "router", "entry", "exit"
    configuration: dict  # JSONB — type-specific config, structure varies by node_type
    position_x: float | None  # For visual editor (Layer 3+)
    position_y: float | None

class Edge:
    id: UUID
    graph_id: UUID  # FK → Graph
    source_node_id: UUID  # FK → Node
    target_node_id: UUID  # FK → Node
    edge_type: str  # "unconditional" or "conditional"
    condition: str | None  # Routing expression for conditional edges

class Prompt:
    id: UUID
    agent_id: UUID  # FK → Agent
    name: str
    content: str  # Template text with variable placeholders
    variables: list[str]  # Variable names extracted from content
    version: int  # Monotonically increasing per agent+name
    is_active: bool  # One active version per agent+name

class KnowledgeBase:
    id: UUID
    agent_id: UUID  # FK → Agent
    name: str
    description: str | None

class Document:
    id: UUID
    knowledge_base_id: UUID  # FK → KnowledgeBase
    name: str
    source: str  # Original file path or URL
    status: str  # "pending", "processing", "ready", "failed"

class DocumentChunk:
    id: UUID
    document_id: UUID  # FK → Document
    content: str  # Chunk text
    embedding: Vector  # pgvector column, dimension set at migration time
    chunk_index: int  # Order within document

class TestSet:
    id: UUID
    agent_id: UUID  # FK → Agent
    name: str
    description: str | None

class TestCase:
    id: UUID
    test_set_id: UUID  # FK → TestSet
    name: str
    turns: list[dict]  # JSONB — ordered list of conversation turns

class TestRun:
    id: UUID
    test_set_id: UUID  # FK → TestSet
    agent_id: UUID  # FK → Agent
    status: str  # "pending", "running", "completed", "failed"
    started_at: datetime | None
    completed_at: datetime | None

class TestResult:
    id: UUID
    test_run_id: UUID  # FK → TestRun
    test_case_id: UUID  # FK → TestCase
    status: str  # "passed", "failed", "error"
    scores: dict  # JSONB — evaluator scores
    transcript: list[dict]  # JSONB — actual conversation turns
```

**Modified Entities:**

- N/A — greenfield project, no existing entities

**State Requirements:**

- All entity state persists in PostgreSQL
- No transient state in Layer 1 — all operations are stateless CRUD
- Derived state (e.g., "active prompt version") resolved by query filters, not stored separately

---

### 3.5 User Experience

N/A — Layer 1 has no user-facing interface. All entities and repositories are consumed programmatically by later layers.

**User Journey:**

1. N/A — no direct user interaction in this layer

**UI/UX Changes:**

- N/A — no frontend or API in scope

---

### 3.6 Error Handling & Edge Cases

**Error Scenarios:**

| Error Condition | Expected Behaviour | User Experience |
|---|---|---|
| Duplicate agent name on create | Database raises `IntegrityError`; repository translates to a domain-specific exception | N/A — programmatic consumer receives typed error |
| Foreign key violation (e.g., create Node with non-existent Graph ID) | Database raises `IntegrityError`; repository surfaces the constraint violation | N/A — caller receives clear error identifying the missing parent |
| Soft-delete a record that is already deleted | Repository returns the record unchanged (idempotent) | N/A — no visible effect |
| Read a soft-deleted record by ID | Default query filters exclude it; explicit `include_deleted=True` parameter retrieves it | N/A — programmatic API |
| Database connection failure | SQLAlchemy raises `OperationalError`; no retry logic in Layer 1 | N/A — caller handles connection errors |
| Migration conflict (two developers modify models concurrently) | Alembic detects branch and requires manual merge | Developer resolves migration branch |

**Edge Cases:**

- Empty graph (no nodes, no edges)
  - **Handling:** Valid state. A graph starts empty and gains nodes through the Graph Designer in Layer 2.
- Circular edges in a graph
  - **Handling:** Layer 1 stores edges without validation. Graph validation (cycle detection, reachability) belongs to the execution engine in Layer 2.
- Prompt with zero variables
  - **Handling:** Valid. A prompt with static content and no placeholders stores an empty variables list.
- DocumentChunk with null embedding
  - **Handling:** Valid during ingestion. The embedding column accepts null until the embedding pipeline (Layer 2) populates it.
- TestCase with zero turns
  - **Handling:** Valid at model level. The test runner (Layer 3) validates turn count before execution.

---

### 3.7 Security & Privacy

**Security Considerations:**

- SQL injection via ORM parameters
  - **Mitigation:** SQLAlchemy parameterises all queries. No raw SQL strings in repository code.
- Database credential exposure
  - **Mitigation:** Connection string read from environment variable, never hard-coded. `.env` excluded from version control.
- UUID predictability
  - **Mitigation:** UUID v4 (random) for all primary keys. No sequential IDs to enumerate.

**Privacy Implications:**

- Document content stored as plain text in DocumentChunk
  - **Approach:** Layer 1 stores data as provided. Encryption at rest deferred to infrastructure configuration (PostgreSQL TDE or disk encryption). Application-level encryption evaluated if multi-tenancy is introduced.
- No authentication or authorisation in Layer 1
  - **Approach:** Single-user, local-only scope. Auth deferred to Layer 4 if the application is exposed beyond local use.

---

### 3.8 Performance Mitigations

**Data Model Efficiency:**

- Indexes on all foreign key columns — PostgreSQL indexes primary keys automatically; foreign keys require explicit indexes
- Unique constraint on Agent.name — doubles as an index for name lookups
- Composite index on Prompt (agent_id, name, version) for active-version queries
- No denormalisation — normalised schema sufficient for Layer 1 query patterns

**Query & Data Access Patterns:**

- Repository list methods accept `limit` and `offset` parameters for pagination
- No eager loading configured by default — relationships load on access. Eager loading added per query in later layers when N+1 patterns appear
- Bulk insert support in repositories for DocumentChunk (batch creation during ingestion in Layer 2)

**Caching Strategy:**

- N/A — no caching in Layer 1. Foundation layer performs direct database reads. Caching added in service layers when profiling shows a bottleneck.

**Algorithmic Choices:**

- All repository operations are O(1) or O(n) where n is the result set size
- Soft-delete filter adds a `WHERE deleted_at IS NULL` clause — negligible cost with proper indexing

**Explicitly Not Optimising:**

- Connection pooling — SQLAlchemy default pool (5 connections) suffices for single-user, no-HTTP scope
- Query result caching — premature without profiling data
- Read replicas — single-server scope in Layer 1

---

## 4. Dependencies & Constraints

### 4.1 External Dependencies

- PostgreSQL 15+
  - **Purpose:** Primary data store for all entities and vector embeddings
- pgvector extension
  - **Purpose:** Vector column type for DocumentChunk embeddings
- Python 3.12+
  - **Purpose:** Runtime. Modern type syntax (union `|`, generics) used throughout
- uv
  - **Purpose:** Dependency management, virtual environment, lock file
- SQLAlchemy 2.0+
  - **Purpose:** ORM, declarative models, engine/session management
- Alembic
  - **Purpose:** Database schema migrations
- psycopg2
  - **Purpose:** PostgreSQL driver for SQLAlchemy
- pgvector (Python package)
  - **Purpose:** SQLAlchemy column type for pgvector vectors
- pytest
  - **Purpose:** Test framework
- pytest-cov
  - **Purpose:** Coverage reporting
- ruff
  - **Purpose:** Linting
- mypy
  - **Purpose:** Static type checking
- sqlalchemy-stubs or sqlalchemy[mypy]
  - **Purpose:** Mypy plugin for SQLAlchemy type checking
- black
  - **Purpose:** Code formatting

### 4.2 Technical Constraints

- UUID primary keys on all entities
  - **Impact:** Larger index size than integer keys. Acceptable trade-off for avoiding sequential ID leakage and simplifying future multi-tenancy.
- Soft delete via `deleted_at` timestamp — no hard deletes
  - **Impact:** All queries must filter on `deleted_at IS NULL` by default. Repository pattern encapsulates this filter.
- Synchronous code only
  - **Impact:** No async/await patterns. Limits web framework choices in Layer 2 to those supporting sync handlers or providing sync-to-async adapters.
- Files ≤ 500 lines, functions ≤ 75 lines
  - **Impact:** Models split across multiple files by entity group. Repositories split by entity group.
- Tests run against real PostgreSQL — no database mocking
  - **Impact:** Requires a running PostgreSQL instance for test execution. Test database created and torn down per session.

### 4.3 Compatibility Requirements

- N/A — greenfield project with no existing systems, formats, or contracts to maintain compatibility with.

---

## 5. Testing Strategy Principles

### 5.1 Testability Requirements

- All repository methods accept a session (or session factory) as a dependency — enables test isolation via transaction rollback
- Models define relationships declaratively — testable through ORM inspection without database queries
- Database configuration externalised via environment variable — tests point to a dedicated test database
- No global state — each repository instance is stateless beyond its session dependency

### 5.2 Test Coverage Areas

**Functional:**

- Each model creates, reads, updates, and soft-deletes correctly
- Foreign key relationships enforced (cascade behaviour, constraint violations)
- Unique constraints raise appropriate errors on duplicates
- Soft-delete filter excludes deleted records from default queries
- Soft-delete filter includes deleted records when explicitly requested
- Timestamp mixin populates created_at on insert and updated_at on update
- Prompt versioning increments correctly per agent+name pair

**Non-Functional:**

- Migration runs forward (upgrade) and backward (downgrade) without errors
- Repository handles concurrent session access without corruption (transaction isolation)

**Integration:**

- Models map to PostgreSQL tables with correct column types, constraints, and indexes
- pgvector Vector column stores and retrieves embedding data
- Alembic migration generates a schema matching the ORM model definitions

### 5.3 Test Data Requirements

- Factory functions (or pytest fixtures) for each entity — create valid instances with minimal required fields
- Fixture graph: Agent → Graph → Nodes → Edges chain for relationship testing
- Fixture knowledge base: KnowledgeBase → Document → DocumentChunks with sample embeddings
- Fixture test infrastructure: TestSet → TestCases and TestRun → TestResults
- Dedicated test PostgreSQL database — created per test session, dropped after

---

## 6. Migration

### 6.1 Migration Requirements

N/A — greenfield project. No existing data, features, or systems to migrate from.

**Data Migration:**

- N/A — no prior data exists. First Alembic migration creates the full schema from scratch.

**Feature Migration:**

- N/A — no existing features to transition. Layer 1 is the first deliverable.

---

## 7. Open Questions

All resolved during planning.

- **Q:** What embedding dimension should the DocumentChunk Vector column use?
  - **Resolved:** 768 (open-source models, e.g. sentence-transformers, nomic-embed). Changing dimension later requires a new migration and re-embedding all chunks.

- **Q:** Should the Agent–Graph relationship be one-to-one (as designed) or one-to-many to support graph versioning?
  - **Resolved:** One-to-one. Simpler, sufficient for Layer 1. Graph versioning deferred to Layer 2 brainstorming.

- **Q:** Should pytest-postgresql or testcontainers manage the test database lifecycle?
  - **Resolved:** pytest-postgresql. Lightweight fixtures for an existing PostgreSQL server. No Docker dependency. Faster test startup.

- **Q:** Should repositories return ORM model instances directly or map to separate domain dataclasses?
  - **Resolved:** ORM instances directly. Simpler, no mapping boilerplate. Domain dataclasses evaluated when the service layer (Layer 2) reveals the need.

---

## 8. References

**Related Documents:**

- Decisions document: `planning/layer1-foundation-decisions.md`
- Planning document: `planning/layer1-foundation-plan.md` (created after design approval)
- Test manifest: `planning/layer1-foundation-tests.md` (created during planning)
- Project overview: `CLAUDE.md`

**External Resources:**

- SQLAlchemy 2.0 documentation
- Alembic migration tutorial
- pgvector GitHub repository and usage guide
- uv documentation (Astral)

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

**Approved by:**

---

## Implementation Notes

### Deviations from Design

- **No deviations.** The implementation followed the design exactly as specified. All 12 entities, both mixins, the repository pattern, and Alembic migrations were delivered as designed.

### Patterns Established

- **Repository pattern with session injection:** All repository classes accept a SQLAlchemy ``Session`` via constructor. This enables test isolation through transaction rollback without mocking.
- **Domain exception translation:** Repositories catch raw ``IntegrityError`` from PostgreSQL and raise domain-specific exceptions (``DuplicateEntityError``, ``ForeignKeyViolationError``) for cleaner error handling in consuming layers.
- **Transaction rollback test isolation:** Each test runs inside a nested transaction that rolls back after the test, providing full database isolation without recreating the schema.
- **pgvector integration:** The ``DocumentChunk.embedding`` column uses ``Vector(768)`` from the pgvector SQLAlchemy extension. The pgvector package has no ``py.typed`` marker, so imports use ``# type: ignore[import-untyped]``.

### Known Limitations

- PytestCollectionWarning for ``TestCase``, ``TestRun``, ``TestResult``, ``TestSet`` model class names — benign, caused by pytest's collection heuristics matching class name prefixes.
- SAWarning for FK violation tests — the transaction gets deassociated from the connection when IntegrityError is raised, which is expected behaviour.
- No connection pooling tuning — SQLAlchemy defaults suffice for the current single-user, no-HTTP scope.

**Next step:** Layer 2 brainstorming
