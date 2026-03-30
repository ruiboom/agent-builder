# Agent Builder

A visual tool for designing, building, and testing conversational AI agents powered by LangGraph.

## What It Does

- **Graph Editor** — Design agent workflows visually with a drag-and-drop node editor (React Flow). Add LLM nodes, knowledge retrieval nodes, conditional routing, and custom logic.
- **Knowledge Base** — Upload documents, automatically chunk and embed them (sentence-transformers), and store vectors in pgvector for retrieval-augmented generation.
- **Prompt Management** — Version-controlled prompt templates with Jinja2 variable interpolation. Create variants, activate/rollback, and A/B test prompts.
- **Chat Testing** — Interactive chat interface to test agents in real time. Inspect state, view conversation history, and iterate on agent behaviour.
- **Automated Evaluation** — Run multi-turn test conversations, score responses with pluggable evaluators (exact match, contains, semantic similarity), compare runs, and detect regressions.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, FastAPI |
| Agent Engine | LangGraph |
| LLM | Claude (via LiteLLM) |
| Frontend | React, Vite, React Flow |
| Database | PostgreSQL 17 + pgvector |
| ORM | SQLAlchemy 2.0, Alembic |
| Embeddings | sentence-transformers (all-mpnet-base-v2, 768-dim) |

## Quick Start

### Prerequisites

- Python 3.12+
- Node.js 18+
- PostgreSQL 17+ with the pgvector extension
- An Anthropic API key

### Setup

```bash
# 1. Clone the repo
git clone <repo-url> && cd agent-builder

# 2. Copy environment template and add your API key
cp .env.example .env
# Edit .env and set ANTHROPIC_API_KEY=sk-ant-...

# 3. Start everything (installs deps, runs migrations, starts API + UI)
./dev.sh

# 4. Open http://localhost:5173
```

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DATABASE_URL` | Yes | — | PostgreSQL connection string |
| `ANTHROPIC_API_KEY` | Yes | — | Anthropic API key for Claude |
| `LLM_MODEL` | No | `anthropic/claude-sonnet-4-5-20250929` | LiteLLM model identifier |
| `LOG_LEVEL` | No | `INFO` | Python logging level |

## Project Structure

```
scripts/
  api/              # FastAPI routes, schemas, dependency injection
  core/
    agent/          # GraphAgent, NodeExecutor, LLM provider (LiteLLM)
    graph/          # Graph validation, compilation to LangGraph StateGraph
    knowledge/      # Document ingestion, chunking, embedding, vector search
    prompt/         # Prompt versioning and Jinja2 rendering
    testing/        # Test runner, evaluators, test set generation, run comparison
  models/           # SQLAlchemy ORM models
  storage/          # Repository pattern, database session management
  ui/               # React frontend (Vite + React Flow)
tests/              # Unit and integration tests
```

## How It Works

1. **Design** — Build an agent graph in the visual editor: add nodes (LLM, knowledge retrieval, custom), connect them with edges, and configure conditional routing.
2. **Configure** — Attach prompts and knowledge bases to nodes. Set up state management and variable passing between nodes.
3. **Test** — Chat with your agent in the built-in test interface. The backend compiles your graph into a LangGraph StateGraph, executes it with real LLM calls, and streams responses back.
4. **Evaluate** — Create test sets with expected outputs, run automated evaluations, compare results across runs, and catch regressions.

## Running Tests

```bash
# Requires a test database (ruiboom_test)
uv run pytest

# With coverage
uv run pytest --cov --cov-report=term-missing
```

## Development

```bash
# Start API server (port 8000)
make dev-api

# Start UI dev server (port 5173) — proxies /api to backend
make dev-ui

# Lint
uv run ruff check scripts/ tests/

# Type check
uv run mypy scripts/ tests/

# Format
uv run black scripts/ tests/
```
