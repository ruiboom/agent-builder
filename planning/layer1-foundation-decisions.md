# Layer 1: Foundation — Decisions

**Status:** In Progress

---

## Understanding Summary

**Problem:** No tooling exists for building, managing, or testing LangGraph agents. All development happens through manual scripting, in-line prompts, and ad-hoc conversation testing. This project needs a structural foundation before any features can be built.

**Acceptance Criteria:**

- [ ] All core domain entities defined (agents, graphs, nodes, edges, prompts, knowledge bases, test sets, test runs)
- [ ] Database schema created with migrations
- [ ] Repository pattern in place for data access
- [ ] Full test coverage meeting thresholds (90% lines, 90% functions, 70% branches)
- [ ] Project runs pytest, ruff, mypy, black cleanly

**Out of Scope:**

- LangGraph execution engine — deferred to Layer 2
- API routes and HTTP layer — deferred to Layer 2
- Frontend — deferred to Layer 3/4
- Document ingestion and embedding — deferred to Layer 2
- LLM calls — deferred to Layer 2
- Test runner and evaluation — deferred to Layer 3
- Vector store setup — deferred to Layer 2

**Constraints:**

- Python only, production code in `scripts/`, tests in `tests/`
- TDD via agentic-framework skills
- pytest, ruff, mypy, black must all pass
- Files ≤ 500 lines, functions ≤ 75 lines
- UK English throughout
- Database, vector store, web framework, and frontend technology not yet chosen

---

## Evaluation: Database Technology

### Impact Assessment

| Criterion | A: PostgreSQL + pgvector | B: SQLite + ChromaDB | C: PostgreSQL + Qdrant |
|---|---|---|---|
| Complexity | Single connection layer, one migration system | Two storage backends, two connection patterns | Two servers, two client libraries |
| Breaking changes | None (greenfield) | None (greenfield) | None (greenfield) |
| Pattern alignment | Standard for production Python | Common for prototypes | Common for high-scale vector search |
| Reversibility | Simple rollback — swap driver layer | Simple rollback — swap either backend | Simple rollback — swap vector backend |
| New dependencies | psycopg2/asyncpg, SQLAlchemy, pgvector | sqlite3 (stdlib), chromadb | psycopg2/asyncpg, SQLAlchemy, qdrant-client |

### Analysis

- **A — PostgreSQL + pgvector:** Single database for all data. One migration system, one backup strategy, joins across relational and vector data. Requires running a server. pgvector less performant than dedicated engines at billions of vectors. Assumes moderate vector scale.
- **B — SQLite + ChromaDB:** Zero server setup. SQLite lacks concurrent writes; ChromaDB is separate storage with no referential integrity to relational data. Assumes single-user, no concurrency.
- **C — PostgreSQL + Qdrant:** Advanced vector features (filtering, quantisation). Two servers, two systems, no cross-system joins. Assumes vector performance is a critical bottleneck.

### Decision: PostgreSQL + pgvector

Single database simplifies the storage layer. Foreign key integrity between agent definitions and document chunks. Moderate vector scale is sufficient. Migration from SQLite mid-project costs more than starting with PostgreSQL. Repository pattern abstracts the driver for future swaps.

**Runner-up rejected:** SQLite + ChromaDB splits storage with no referential integrity. Single-writer limitation blocks async test execution in Layer 3.

**Reversibility:** Simple rollback.

---

## Evaluation: ORM and Migration Tooling

### Impact Assessment

| Criterion | A: SQLAlchemy ORM + Alembic | B: SQLAlchemy Core + Alembic | C: Raw psycopg + custom |
|---|---|---|---|
| Complexity | Models as Python classes, auto-migrations | Table definitions, explicit queries | Full control, manual migration management |
| Pattern alignment | Standard for Python web apps | Less common but well-supported | Unusual for projects this size |
| Reversibility | Simple rollback — swap ORM layer | Simple rollback | Permanent — no migration framework |
| New dependencies | sqlalchemy, alembic | sqlalchemy, alembic | psycopg only |

### Analysis

- **A — SQLAlchemy ORM + Alembic:** Domain models map to tables. Alembic auto-generates migrations from model changes. Mypy plugin provides type-checked queries. ORM magic (lazy loading, identity map) can hide performance problems.
- **B — SQLAlchemy Core + Alembic:** Explicit queries with no hidden behaviour. More boilerplate — manual mapping between results and domain objects.
- **C — Raw psycopg + custom:** Zero abstraction, full SQL control. Manual migration management, no type safety on queries.

### Decision: SQLAlchemy ORM + Alembic

The domain model is deeply relational (agents, graphs, nodes, edges, prompts, knowledge bases, test sets, test runs) with many foreign key relationships. ORM mapping reduces repository boilerplate. Alembic auto-generates migrations from model diffs. The mypy SQLAlchemy plugin catches type errors at analysis time.

**Runner-up rejected:** SQLAlchemy Core provides the same migration tooling but adds manual mapping boilerplate the ORM eliminates. For a model-heavy foundation layer, the ORM pays for itself.

**Reversibility:** Simple rollback — repository pattern isolates ORM usage.

---

## Evaluation: Dependency Management

### Impact Assessment

| Criterion | A: Poetry | B: pip + pyproject.toml | C: uv |
|---|---|---|---|
| Complexity | Single tool for deps + venv + build | Separate tools (pip, pip-compile, venv) | Single tool, drop-in pip replacement |
| Pattern alignment | Widely adopted in Python | Standard tooling, no extras | Growing adoption, Astral ecosystem (ruff) |
| Reversibility | Simple rollback — all use pyproject.toml | Simple rollback | Simple rollback |
| New dependencies | poetry CLI | pip-tools | uv CLI |

### Analysis

- **A — Poetry:** Mature, well-documented, handles dependency groups, single lock file. Slower resolver than uv. Custom build backend can conflict with some packages.
- **B — pip + pyproject.toml:** No extra tooling, standard Python. No built-in lock file without pip-tools. Manual venv management. Multiple tools to coordinate.
- **C — uv:** 10-100x faster resolution and installation. Built by Astral (ruff's creators). Native pyproject.toml, lock file, venv management. Newer, less battle-tested.

### Decision: uv

Handles everything Poetry does at higher speed. Shares the Astral ecosystem with ruff. pyproject.toml format is standard PEP 621 — switching away requires no file format changes. Speed compounds across repeated installs during TDD cycles.

**Runner-up rejected:** Poetry is mature but slower. Both produce standard pyproject.toml files, so migration cost between them is near zero.

**Reversibility:** Simple rollback — standard pyproject.toml format.

---

## Evaluation: Async vs Sync (Database/Repository Layer)

### Impact Assessment

| Criterion | A: Sync | B: Async from start | C: Sync now, async later |
|---|---|---|---|
| Complexity | Standard Python, no async fixtures | async/await throughout, async test fixtures | Sync foundation, adapter layer later |
| Pattern alignment | Simpler for foundation with no HTTP server | Required for async web frameworks (FastAPI) | Defers the decision |
| Reversibility | Permanent — retrofit costly but contained by repo pattern | Simple rollback to sync | Simple rollback — adapter isolated |
| New dependencies | psycopg2 | asyncpg, sqlalchemy[asyncio] | psycopg2 now, asyncpg later |

### Analysis

- **A — Sync:** Simpler code, simpler tests. Layer 1 has no HTTP server — async provides no benefit. Retrofit surface contained to storage layer via repository pattern.
- **B — Async from start:** Ready for async web framework. Adds complexity to every test (async fixtures, event loop management) for zero benefit in Layer 1.
- **C — Sync now, async later:** Defers complexity. Adapter layer adds indirection. Two patterns during transition.

### Decision: Synchronous

Layer 1 has no HTTP server and no concurrent I/O. Async adds test complexity for zero benefit at this stage. The web framework decision happens in Layer 2 — if it requires async, the repository pattern limits the retrofit to the storage layer.

**Runner-up rejected:** Async from start (B) adds complexity to every test for a benefit that materialises only in Layer 2. YAGNI.

**Reversibility:** Permanent for initial code, but repository pattern contains the retrofit surface.

---

## 1. Problem & Goals

No tooling exists for building or testing LangGraph agents. Development relies on manual scripting, in-line prompts, and ad-hoc conversation testing. This creates a fragile, unrepeatable workflow that scales poorly as agent complexity grows.

Layer 1 delivers the structural foundation: core domain models for all six modules, a PostgreSQL database schema with migrations, and a repository pattern for data access. No execution, no API, no frontend — structure only.

**Success:** A Python project where all domain entities (agents, graphs, nodes, edges, prompts, knowledge bases, test sets, test runs) are defined as SQLAlchemy models with tested repositories, and pytest/ruff/mypy/black all pass cleanly.

---

## 2. Solution & Decisions

PostgreSQL with pgvector as the single database. SQLAlchemy ORM with Alembic for models and migrations. uv for dependency management. Synchronous code throughout.

### Decision Card 1: Database — PostgreSQL + pgvector

**Category:** Architectural
**Choice:** Single PostgreSQL database with pgvector extension
**Rationale:** Unified storage with foreign key integrity across relational and vector data. One migration system, one backup strategy.

**Rejected:**
- SQLite + ChromaDB: No referential integrity, single-writer limitation
- PostgreSQL + Qdrant: Operational overhead for unneeded vector performance

**Plan Handoff:**
- **Affects:** Storage layer, all repositories
- **Constraint:** All data access through repository pattern
- **Reversibility:** Simple rollback

### Decision Card 2: ORM — SQLAlchemy ORM + Alembic

**Category:** Data Model
**Choice:** SQLAlchemy ORM with Alembic migrations
**Rationale:** Deeply relational domain model benefits from ORM mapping. Alembic auto-generates migrations. Mypy plugin provides type safety.

**Rejected:**
- SQLAlchemy Core: Unnecessary boilerplate for model-heavy layer
- Raw SQL: No migration framework

**Plan Handoff:**
- **Affects:** Models and storage layers
- **Constraint:** Models defined as SQLAlchemy declarative classes
- **Reversibility:** Simple rollback

### Decision Card 3: Dependencies — uv

**Category:** Architectural
**Choice:** uv for dependency management
**Rationale:** Fast resolution, Astral ecosystem alignment with ruff, standard PEP 621 pyproject.toml.

**Rejected:**
- Poetry: Slower, same format
- pip + pyproject.toml: Multiple tools to coordinate

**Plan Handoff:**
- **Affects:** Project configuration
- **Constraint:** pyproject.toml as single source of truth
- **Reversibility:** Simple rollback

### Decision Card 4: Sync/Async — Synchronous

**Category:** Architectural
**Choice:** Synchronous database and repository layer
**Rationale:** No HTTP server or concurrent I/O in Layer 1. Repository pattern contains future retrofit.

**Rejected:**
- Async from start: YAGNI — adds test complexity for zero benefit
- Sync-then-adapter: Unnecessary indirection

**Plan Handoff:**
- **Affects:** All storage code
- **Constraint:** No async/await in Layer 1
- **Reversibility:** Permanent, retrofit surface contained by repository pattern

---

## 3. Architecture & Data

### Components

| Component | Responsibility | Dependencies |
|---|---|---|
| `scripts/models/base.py` | Declarative base, shared mixins (timestamps, soft delete) | SQLAlchemy |
| `scripts/models/` | SQLAlchemy ORM models — one file per domain entity group | SQLAlchemy, base.py |
| `scripts/storage/database.py` | Session factory, engine configuration, connection management | SQLAlchemy, psycopg2 |
| `scripts/storage/` | Repository classes — CRUD operations per entity | models layer, database.py |

### Core Entities

- **Agent** — top-level container. Name, description, status. References one Graph.
- **Graph** — agent conversation flow. Contains Nodes and Edges.
- **Node** — graph step (LLM call, tool call, router, entry, exit). Type and configuration.
- **Edge** — connection between nodes. Unconditional or conditional with routing logic.
- **Prompt** — versioned prompt template. Belongs to Agent. Content, variables, version number.
- **KnowledgeBase** — document collection for retrieval. Belongs to Agent.
- **Document** — uploaded document within KnowledgeBase. Source, status.
- **DocumentChunk** — embedded chunk of Document. Text and embedding vector (pgvector).
- **TestSet** — collection of test scenarios for an Agent.
- **TestCase** — single multi-turn conversation scenario within TestSet.
- **TestRun** — execution record of TestSet against Agent version.
- **TestResult** — per-TestCase outcome within TestRun. Scores and conversation transcript.

### Key Relationships

- Agent → Graph (one-to-one)
- Graph → Node (one-to-many), Graph → Edge (one-to-many)
- Edge → Node (source and target, many-to-one each)
- Agent → Prompt (one-to-many, versioned)
- Agent → KnowledgeBase (one-to-many)
- KnowledgeBase → Document (one-to-many)
- Document → DocumentChunk (one-to-many)
- Agent → TestSet (one-to-many)
- TestSet → TestCase (one-to-many)
- TestSet → TestRun (one-to-many)
- TestRun → TestResult (one-to-many)
- TestResult → TestCase (many-to-one)

---

## 4. Constraints

### External Dependencies

- PostgreSQL (running server, local or Docker)
- pgvector extension (installed in PostgreSQL)
- Python 3.12+ (modern type syntax)
- uv (dependency management)

### Technical Constraints

- UUID primary keys on all entities — avoids sequential ID leakage, simplifies future multi-tenancy
- Timestamps on all entities (created_at, updated_at) via shared mixin
- Soft delete via `deleted_at` timestamp — no hard deletes in Layer 1
- Foreign key constraints enforced at database level
- DocumentChunk embedding column uses pgvector `Vector` type — dimension set at migration time
- Tests use a dedicated test database, created and torn down per test session via pytest fixtures

### Testing Constraints

- Repository tests run against real PostgreSQL (no mocking the database)
- pytest-postgresql or testcontainers for test database lifecycle
- Each test gets a clean transaction, rolled back after the test

### Performance Constraints (Layer 1 only)

- No caching — premature for a foundation layer
- No connection pooling configuration — default SQLAlchemy pool suffices
- No query optimisation beyond proper indexing — optimise when profiling shows a problem

---
