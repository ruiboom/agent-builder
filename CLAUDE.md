# Agent Builder (ruiboom)

## Project Overview

An agent builder application built on LangGraph. Enables users to design, build, test and iterate on conversational AI agents through a visual interface and structured tooling.

**Status:** All layers complete. Production-ready local agent builder with API, execution engine, testing infrastructure, frontend, structured logging, and developer tooling.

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

### Decided (Layer 1–3)

- **Database:** PostgreSQL 17 + pgvector (768-dimension embeddings)
- **ORM:** SQLAlchemy 2.0+ with Alembic migrations
- **Dependencies:** uv (pyproject.toml as single source of truth)
- **Sync/Async:** Synchronous (repository pattern contains async retrofit surface)
- **Embedding:** sentence-transformers (`all-mpnet-base-v2`, 768-dim, local)
- **Templating:** Jinja2 for prompt variable interpolation and test case generation
- **Graph Compilation:** LangGraph StateGraph with `AgentState` TypedDict and optional `node_fn_builder`
- **Agent Abstraction:** Protocol-based `ConversationAgent` (send/reset interface)
- **Evaluator Pattern:** Protocol-based `Evaluator` with pluggable implementations
- **Regression Detection:** Threshold-based score diff comparison (default 0.1)

### Decided (Layer 4)

- **Web Framework:** FastAPI (async-first, Pydantic integration, OpenAPI docs)
- **Frontend:** React with Vite (React Flow for graph editor)
- **LLM Provider Abstraction:** LiteLLM behind `LLMProvider` protocol
- **Default LLM:** Claude Sonnet 4.5 via LiteLLM (`anthropic/claude-sonnet-4-5-20250929`), configurable via `LLM_MODEL` env var
- **State Persistence:** In-memory ChatStore (chat sessions) + PostgreSQL (test runs)
- **Deployment:** Local developer tool (single user, no auth)
- **Task Queue:** Not needed (local tool — synchronous execution sufficient)
- **Observability:** Structured logging + stored transcripts (no external services)
- **Authentication:** None (local-only scope)

---

## Project Structure

```
scripts/                  # All production code
  core/                   # Domain logic — services consuming repositories
    agent/                # GraphAgent, NodeExecutor, LLMProvider (LiteLLM)
    graph/                # GraphValidator, GraphCompiler, domain types
    knowledge/            # KnowledgePipeline, VectorSearch, EmbeddingProvider, chunking
    prompt/               # PromptService (versioning, rendering)
    testing/              # TestRunner, evaluators, TestSetGenerator, RunComparator
  models/                 # SQLAlchemy ORM models (12 entities)
  storage/                # Database access — repositories, session management
    repositories/         # BaseRepository subclasses per domain + DocumentRepository
  api/                    # HTTP layer — routes, dependencies, serialisation
    routers/              # FastAPI routers (agents, graphs, nodes, edges, knowledge, prompts, execution, chat)
    schemas/              # Pydantic request/response models per domain
    chat_store.py         # In-memory chat session store (singleton)
    dependencies.py       # Dependency injection (session, repos, services, graph agent factory)
    exceptions.py         # Exception-to-HTTP-status mapping
    main.py               # create_app() factory
  ui/                     # Frontend assets (React + Vite)
tests/                    # All test code — mirrors scripts/ structure
  unit/
    core/                 # Service unit tests (stubs/mocks)
    models/               # ORM model tests
    storage/              # Repository tests
  integration/            # Tests requiring real PostgreSQL (vector search, migrations)
planning/                 # Design docs, plans, test manifests
dev.sh                    # One-command startup script (API + UI + pre-flight checks)
Makefile                  # Individual make targets (dev-api, dev-ui, test, lint, etc.)
.env.example              # Required environment variables template
```

### Service Layer Pattern (Layers 2–3)

Services in `scripts/core/` follow these rules:
- Constructor accepts repository instances and providers (dependency injection)
- All data access through repository methods — no direct session usage (except `VectorSearch`)
- Services raise domain exceptions (`EntityNotFoundError`, `GraphNotValidatedError`)
- Services are stateless — no instance-level caching
- Protocol-based abstractions for extensibility (`ConversationAgent`, `Evaluator`)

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

### Layer 2: Agent Execution ✅
5. **Graph validation and compilation** — GraphValidator (structural checks), GraphCompiler (LangGraph StateGraph)
6. **Knowledge pipeline** — document ingestion, chunking, embedding via sentence-transformers, pgvector similarity search
7. **Prompt management** — version management (create, activate, rollback), Jinja2 template rendering

### Layer 3: Testing Infrastructure ✅
8. **Test Runner** — multi-turn conversation execution, status lifecycle, per-case scoring
9. **Evaluators** — ExactMatchEvaluator, ContainsEvaluator, SemanticSimilarityEvaluator
10. **Test Set Generator** — Jinja2 templates, persona system, conversation synthesis
11. **Run Comparison** — per-case score diffs, threshold-based regression detection

### Layer 4: Integration and Polish
**Layer 4a: API + Real Execution Core ✅**
12. **FastAPI setup** — app scaffold, dependency injection, exception handlers
13. **Agent/Graph API** — CRUD endpoints for agents and graphs
14. **LLM provider integration** — LiteLLM wrapper behind `LLMProvider` protocol
15. **Real node execution** — replace placeholders with LLM calls, wire knowledge retrieval
16. **Knowledge/Prompt API** — endpoints for document ingestion, prompt management

**Layer 4b: Testing API + Manual Chat ✅**
17. **Testing API** — endpoints for test sets, runs, results, comparisons, evaluators
18. **Manual chat endpoint** — REST-based chat sessions (create, send, history, reset, delete)
19. **State persistence** — in-memory ChatStore for chat, PostgreSQL for test runs

**Layer 4c: React Frontend ✅**
20. **React scaffold** — Vite setup, routing, API client
21. **Agent management UI** — list, create, edit agents
22. **Graph editor** — React Flow integration
23. **Test dashboard** — run tests, view results, compare runs
24. **Chat interface** — manual agent testing

**Layer 4d: Polish ✅**
25. **Structured logging** — configure_logging, RequestLoggingMiddleware, exception/router/service loggers
26. **Error handling polish** — RuntimeError → 502 handler, removed local JSONResponse catches
27. **Developer experience** — Makefile, docker-compose.yml, expanded .env.example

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

Requires PostgreSQL 17+ with pgvector extension installed, and an Anthropic API key.

### Quick Start

```bash
# 1. Copy environment template and add your Anthropic API key
cp .env.example .env
# Edit .env and set ANTHROPIC_API_KEY=sk-ant-...

# 2. Start everything (installs deps, runs migrations, starts API + UI)
./dev.sh

# 3. Open http://localhost:5173 in your browser
```

### Manual Setup

```bash
# Set DATABASE_URL environment variable
export DATABASE_URL=postgresql://localhost:5432/ruiboom

# Install dependencies
uv sync
cd scripts/ui && npm install && cd ../..

# Run migrations
uv run alembic upgrade head

# Start API server (port 8000) — loads .env automatically
make dev-api

# Start UI server (port 5173) — in a separate terminal
make dev-ui
```

### Environment Variables (.env)

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DATABASE_URL` | Yes | — | PostgreSQL connection string |
| `ANTHROPIC_API_KEY` | Yes | — | Anthropic API key for Claude |
| `LLM_MODEL` | No | `anthropic/claude-sonnet-4-5-20250929` | LiteLLM model identifier |
| `LOG_LEVEL` | No | `INFO` | Python logging level |

### Running Tests

```bash
# Run tests (requires test database: ruiboom_test)
uv run pytest

# Run with coverage
uv run pytest --cov --cov-report=term-missing
```

---

## Chat Execution Pipeline

The chat UI follows this flow:

```
Frontend (React)                     Backend (FastAPI)
──────────────                       ────────────────
ChatInterfacePage                    POST /api/chat/sessions
  → useCreateSession()         →       → get_graph_agent_factory()
                                         → look up Agent + Graph
                                         → compile StateGraph with real NodeExecutor
                                         → return GraphAgent
                                       → ChatStore.create_session()
                               ←     ← { session_id }

MessageInput.onSend()                POST /api/chat/sessions/{id}/messages
  → useSendMessage()           →       → ChatStore.send_message()
                                         → GraphAgent.send(message)
                                           → NodeExecutor → LiteLLM → Claude
                               ←     ← { response }

useChatHistory()                     GET /api/chat/sessions/{id}/history
                               →       → ChatStore.get_session().messages
                               ←     ← { messages: [{role, content}, ...] }
```

Key implementation details:
- `GraphCompiler.compile()` accepts an optional `node_fn_builder` parameter to inject real node functions (LLM calls, knowledge retrieval, prompt rendering) instead of placeholders
- `get_graph_agent_factory()` in `dependencies.py` wires up the full pipeline: `GraphCompiler` + `NodeExecutor` + `LiteLLMProvider`
- Chat sessions are in-memory (lost on server restart) — sufficient for local dev/testing
- The Vite dev server proxies `/api` requests to the FastAPI backend on port 8000

---

## Current Phase

**All layers complete.** 333 tests passing, ruff/mypy/black clean.

Sub-layers:
- **4a:** FastAPI setup, Agent/Graph/Knowledge/Prompt APIs, LLM provider, real node execution — **complete**
- **4b:** Testing API, manual chat (REST sessions), state persistence — **complete**
- **4c:** React frontend (Vite, React Flow, agent UI, test dashboard, chat) — **complete**
- **4d:** Structured logging, error handling standardisation, Makefile/docker-compose — **complete**
- **4e:** Chat UI wiring — graph agent factory, Claude integration, frontend fixes — **complete**
