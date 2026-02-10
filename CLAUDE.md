# Agent Builder (ruiboom)

## Project Overview

An agent builder application built on LangGraph. Enables users to design, build, test and iterate on conversational AI agents through a visual interface and structured tooling.

**Status:** Layer 1 (Foundation) complete. Data models, repositories, and migrations delivered.

---

## Core Modules

| Module | Purpose |
|--------|---------|
| **Graph Designer** | Visual editor for building LangGraph agent graphs — nodes, edges, conditional routing, state management |
| **Knowledge Base Management** | Upload, chunk, embed and manage documents that agents can retrieve during conversations |
| **Prompt Management** | Version-controlled prompt templates with variable interpolation, A/B variants and rollback |
| **Manual Test UI** | Interactive chat interface for ad-hoc agent testing with state inspection and step-through debugging |
| **Test Set Generator** | Generate synthetic multi-turn conversation datasets from seed scenarios and personas |
| **Test Framework** | Automated evaluation harness — run multi-turn conversations, score responses, compare runs, track regressions |

---

## Technology Decisions

### Confirmed

- **Language:** Python (all)
- **Agent Framework:** LangGraph (core graph execution engine)
- **Testing:** pytest
- **Linting:** ruff
- **Type Checking:** mypy
- **Formatting:** black
- **Development Process:** TDD via agentic-framework skills

### Decided (Layer 1)

- **Database:** PostgreSQL 17 + pgvector (768-dimension embeddings)
- **ORM:** SQLAlchemy 2.0+ with Alembic migrations
- **Dependencies:** uv (pyproject.toml as single source of truth)
- **Sync/Async:** Synchronous in Layer 1 (repository pattern contains async retrofit surface)

### To Decide (During Brainstorming)

- **Web Framework:** FastAPI vs Django vs Litestar
- **Frontend:** React vs Svelte vs server-rendered (HTMX/Jinja)
- **LLM Provider Abstraction:** LiteLLM vs direct provider SDKs vs LangChain models
- **State Persistence:** LangGraph checkpointer (SQLite/PostgreSQL) vs custom
- **Task Queue:** Celery vs Dramatiq vs arq (for async test runs)
- **Observability:** LangSmith vs Langfuse vs custom tracing
- **Authentication:** Simple auth vs OAuth (scope-dependent)

---

## Project Structure (Planned)

```
scripts/                  # All production code
  api/                    # HTTP layer — routes, middleware, serialisation
  core/                   # Domain logic — graph execution, evaluation engine
  models/                 # Data models and database entities
  services/               # Business logic — orchestration between core and storage
  storage/                # Database access, vector store, file storage
  ui/                     # Frontend assets (if server-rendered) or API client
tests/                    # All test code — mirrors scripts/ structure
  unit/
  integration/
  e2e/
planning/                 # Design docs, plans, test manifests (agentic-framework output)
agentic-framework/        # Development skills and rules (DO NOT MODIFY)
```

---

## Development Workflow

This project uses the agentic-framework for all code changes. Every feature follows:

```
BRAINSTORM -> DESIGN -> PLAN -> TEST MANIFEST -> RED -> GREEN -> REFACTOR -> DOCS
```

Human approval gates (marked with a stop) exist between every phase. No phase may be skipped.

### Key Rules

- **TDD always** — no production code without a failing test
- **Files <= 500 lines, functions <= 75 lines**
- **UK English** throughout
- **Coverage:** lines 90%, functions 90%, branches 70%
- **No code changes without an active skill** — see `AGENTS.md` for routing
- **No commit attribution tags** — no Co-Authored-By in commits

---

## Planning Approach

This is a large project. We will plan it in layers:

### Layer 1: Foundation ✅
1. **Repository setup** — project structure, dependencies, configuration
2. **Core data models** — 12 entities as SQLAlchemy ORM models with relationships and constraints
3. **Database and storage layer** — PostgreSQL schema with Alembic migrations, repository pattern with CRUD
4. **LangGraph integration** — deferred to Layer 2 (graph builder, state management, execution engine)

### Layer 2: Agent Execution
5. **Graph Designer backend** — CRUD for graph definitions, validation, compilation to LangGraph
6. **Knowledge Base pipeline** — document ingestion, chunking, embedding, retrieval
7. **Prompt management** — CRUD, versioning, variable resolution

### Layer 3: Testing Infrastructure
8. **Manual Test UI** — chat interface, state inspector, message history
9. **Test Set Generator** — scenario templates, persona system, conversation synthesis
10. **Test Framework** — runner, evaluators, scoring, comparison, regression tracking

### Layer 4: Integration and Polish
11. **End-to-end flows** — designer to execution to evaluation
12. **Observability** — tracing, logging, metrics
13. **API and auth** — if exposing beyond local use

Each layer gets its own brainstorming session. Each module within a layer gets a design doc, plan and test manifest before any code is written.

---

## Conventions

- Source code in `scripts/`, tests in `tests/`
- Use `ruff check scripts/ tests/` for linting
- Use `mypy scripts/ tests/` for type checking
- Use `black scripts/ tests/` for formatting
- Run `pytest` for tests, `pytest --cov --cov-report=term-missing` for coverage
- All commands run directly — no pipes or redirections (breaks auto-approval)

---

## Environment Setup

Requires PostgreSQL 17+ with pgvector extension installed.

```bash
# Set DATABASE_URL environment variable
export DATABASE_URL=postgresql://localhost:5432/ruiboom

# Install dependencies
uv sync

# Run migrations
uv run alembic upgrade head

# Run tests (requires test database: ruiboom_test)
uv run pytest

# Run with coverage
uv run pytest --cov --cov-report=term-missing
```

---

## Current Phase

**Layer 1 complete.** Next step: Brainstorm Layer 2 — Agent Execution. This covers:
- Graph Designer backend (CRUD, validation, compilation to LangGraph)
- Knowledge Base pipeline (ingestion, chunking, embedding, retrieval)
- Prompt management (CRUD, versioning, variable resolution)

Use trigger: `brainstorm` to begin.
