# Layer 2: Agent Execution Planning Document

**Design doc**: `/planning/layer2-agent-execution-design.md`
**Status**: ✅ Completed

---

## Progress

- Phase 0: Open questions resolved, design validated against codebase, design doc updated with 5 revision notes
- Phase 1 (Red): 56 tests written, all failing correctly
- Phase 2 (Green): All 112 tests passing (56 Layer 2 + 56 Layer 1), coverage 92%
- Phase 3 (Refactor): Completed — graph compiler restructured, validator static methods extracted
- Phase 4 (Docs): All documentation updated, statuses set to Completed

**Implementation notes:**
- All planned files created at specified paths
- `PromptRepository.list_active()` added as bonus utility method (not in original plan)
- `langgraph`, `jinja2`, `sentence-transformers` dependencies added to `pyproject.toml`
- No schema migrations — Layer 2 operates on Layer 1 models unchanged

---

## 1. Objective

See layer2-agent-execution-design.md Section 1 (Problem Statement) and Section 2.1 (Goals).

Summary: Add graph validation/compilation, document ingestion/embedding/retrieval, and prompt versioning/rendering services on top of the Layer 1 data foundation.

---

## 2. Scope

See layer2-agent-execution-design.md Section 2 (Goals & Non-Goals) for complete scope definition.

In Scope Summary:
- Graph validation (orphan nodes, missing entry/exit, unreachable nodes, cycles)
- Graph compilation to LangGraph StateGraph (structural skeleton)
- Document ingestion pipeline (chunking, embedding via sentence-transformers, storage)
- Vector similarity search via pgvector cosine distance
- Prompt version management (create, activate, deactivate, rollback)
- Prompt template rendering via Jinja2
- DocumentRepository for Document CRUD
- PromptRepository.list_versions for rollback support
- EmbeddingProvider protocol with SentenceTransformerProvider implementation

Out of Scope Summary:
- HTTP API and routes (Layer 4)
- Frontend and UI (Layer 3+)
- End-to-end graph execution with real LLM calls (Layer 3)
- Test runner execution (Layer 3)
- Authentication and authorisation (Layer 4)
- Jinja2 sandboxing (single-user scope)
- pgvector index on embedding column (deferred until profiling shows need)

---

## 3. Test Strategy Overview

### High-Level Test Areas

Layer 2 adds three independent service modules. Each module has unit tests (with stub/mock dependencies) and integration tests (with real PostgreSQL). Services inject repository instances via constructor, enabling test isolation.

### Module 1: GraphValidator (`scripts/core/graph/validator.py`)

**Unit tests (stub repositories):**

Test 1.1: Rejects graph with no entry node
- Setup: Graph with 2 nodes, both `node_type="llm_call"`, connected by an edge
- Expected: `ValidationResult.is_valid` is False, errors contain `ValidationError` with `error_type="missing_entry"`

Test 1.2: Rejects graph with no exit node
- Setup: Graph with 2 nodes, one `node_type="entry"`, one `node_type="llm_call"`, connected by an edge
- Expected: `ValidationResult.is_valid` is False, errors contain `error_type="missing_exit"`

Test 1.3: Detects orphan nodes (no incoming or outgoing edges)
- Setup: Graph with 3 nodes, 1 edge connecting entry→exit, third node has no edges
- Expected: `error_type="orphan_node"`, `node_ids` contains the orphan node ID

Test 1.4: Detects unreachable nodes from entry
- Setup: Graph with 4 nodes: entry→A, B→exit. B is unreachable from entry.
- Expected: `error_type="unreachable_node"`, `node_ids` contains B's ID

Test 1.5: Detects cycles in acyclic subgraph
- Setup: Graph with entry→A→B→A (cycle), exit node
- Expected: `error_type="cycle_detected"`, `node_ids` contains A and B

Test 1.6: Accepts valid linear graph
- Setup: entry→A→B→exit, all connected
- Expected: `ValidationResult.is_valid` is True, errors is empty

Test 1.7: Accepts valid branching graph
- Setup: entry→A, entry→B, A→exit, B→exit
- Expected: Valid

Test 1.8: Accepts single-node graph (entry+exit same node)
- Setup: 1 node with `node_type="entry_exit"`, no edges
- Expected: Valid

Test 1.9: Returns multiple errors for graph with multiple problems
- Setup: Graph with no entry, no exit, and an orphan node
- Expected: `ValidationResult` contains 3+ errors

Test 1.10: Raises EntityNotFoundError for non-existent graph ID
- Setup: Random UUID not in database
- Expected: Raises `EntityNotFoundError`

### Module 2: GraphCompiler (`scripts/core/graph/compiler.py`)

**Unit tests (stub validator, stub repository):**

Test 2.1: Compiles a valid linear graph to LangGraph StateGraph
- Setup: Validated graph with entry→A→exit
- Expected: Returns a `StateGraph` object with 3 nodes and 2 edges

Test 2.2: Compiles a branching graph with conditional edges
- Setup: Validated graph with entry→A (conditional: true→B, false→C), B→exit, C→exit
- Expected: `StateGraph` with conditional routing

Test 2.3: Refuses to compile an unvalidated graph
- Setup: Call `compile(graph_id)` without prior validation
- Expected: Raises domain exception (`GraphNotValidatedError`)

Test 2.4: Raises EntityNotFoundError for non-existent graph
- Setup: Random UUID
- Expected: Raises `EntityNotFoundError`

### Module 3: KnowledgePipeline (`scripts/core/knowledge/pipeline.py`)

**Unit tests (stub repository, stub embedding provider):**

Test 3.1: Ingests document — creates chunks with embeddings
- Setup: Document with `source` pointing to a temp file with 500 characters, chunk_size=200, overlap=50
- Expected: 3 DocumentChunk rows created, each with non-null embedding (768-dim vector)

Test 3.2: Sets Document.status to "processing" then "ready" on success
- Setup: Valid document and stub embedding provider
- Expected: status transitions from "pending" → "processing" → "ready"

Test 3.3: Sets Document.status to "failed" on embedding provider error
- Setup: Stub provider raises RuntimeError
- Expected: Document.status set to "failed", error propagated

Test 3.4: Rejects document with empty file content
- Setup: Document source points to an empty file
- Expected: Document.status set to "failed", raises error describing empty content

Test 3.5: Creates single chunk for content smaller than chunk_size
- Setup: 100 characters, chunk_size=200
- Expected: 1 DocumentChunk created

Test 3.6: Raises EntityNotFoundError for non-existent document ID
- Setup: Random UUID
- Expected: Raises `EntityNotFoundError`

Test 3.7: Chunks have correct chunk_index values (0-based, sequential)
- Setup: Document producing 3 chunks
- Expected: chunk_index values are 0, 1, 2

Test 3.8: Chunks overlap correctly
- Setup: 500 characters, chunk_size=200, overlap=50
- Expected: chunk[1].content starts 150 characters into original text

### Module 4: EmbeddingProvider protocol and SentenceTransformerProvider (`scripts/core/knowledge/embedding.py`)

**Unit tests:**

Test 4.1: SentenceTransformerProvider.embed returns vectors of dimension 768
- Setup: Call `embed(["hello world"])`
- Expected: Returns list with 1 vector of length 768

Test 4.2: SentenceTransformerProvider.embed handles batch input
- Setup: Call `embed(["text one", "text two", "text three"])`
- Expected: Returns list with 3 vectors, each length 768

Test 4.3: SentenceTransformerProvider.embed raises on empty input list
- Setup: Call `embed([])`
- Expected: Raises ValueError

### Module 5: VectorSearch (`scripts/core/knowledge/search.py`)

**Integration tests (real PostgreSQL with pgvector):**

Test 5.1: Returns chunks ranked by cosine similarity
- Setup: 3 DocumentChunks with distinct embeddings, query vector closest to chunk 2
- Expected: Results ordered with chunk 2 first

Test 5.2: Scopes results to a specific knowledge base
- Setup: Chunks in KB-A and KB-B, search scoped to KB-A
- Expected: Only KB-A chunks returned

Test 5.3: Respects limit parameter
- Setup: 10 chunks, limit=3
- Expected: Returns 3 results

Test 5.4: Returns empty list when no chunks have embeddings
- Setup: Knowledge base with chunks that have null embeddings
- Expected: Empty list

Test 5.5: Returns empty list for empty knowledge base
- Setup: Knowledge base with no documents
- Expected: Empty list

### Module 6: PromptService (`scripts/core/prompt/service.py`)

**Unit tests (real database):**

Test 6.1: create_version auto-increments version number per agent+name
- Setup: Create 3 versions for agent-1, name "system"
- Expected: Versions are 1, 2, 3

Test 6.2: create_version starts at version 1 for new agent+name
- Setup: New agent, new name
- Expected: First version is 1

Test 6.3: activate deactivates other versions for same agent+name
- Setup: 3 versions for agent-1/name "system", activate version 2
- Expected: Version 2 is_active=True, versions 1 and 3 is_active=False

Test 6.4: activate is idempotent on already-active version
- Setup: Version already active, call activate again
- Expected: No state change, no error

Test 6.5: rollback activates a previous version
- Setup: 3 versions, version 3 active, rollback to version 1
- Expected: Version 1 is_active=True, versions 2 and 3 is_active=False

Test 6.6: rollback raises EntityNotFoundError for non-existent version
- Setup: Rollback to version 99
- Expected: Raises `EntityNotFoundError`

Test 6.7: render resolves Jinja2 variables
- Setup: Template `"Hello {{ name }}"`, variables `{"name": "Alice"}`
- Expected: Returns `"Hello Alice"`

Test 6.8: render resolves Jinja2 conditionals
- Setup: Template `"{% if admin %}Admin{% else %}User{% endif %}"`, variables `{"admin": True}`
- Expected: Returns `"Admin"`

Test 6.9: render resolves Jinja2 loops
- Setup: Template `"{% for item in items %}{{ item }} {% endfor %}"`, variables `{"items": ["a", "b"]}`
- Expected: Returns `"a b "`

Test 6.10: render raises UndefinedError for missing variables
- Setup: Template `"Hello {{ name }}"`, variables `{}`
- Expected: Raises Jinja2 `UndefinedError`

Test 6.11: render handles template with no variables
- Setup: Template `"Static prompt"`, variables `{}`
- Expected: Returns `"Static prompt"`

Test 6.12: render raises TemplateSyntaxError for invalid template
- Setup: Template `"Hello {{ name"` (unclosed tag)
- Expected: Raises Jinja2 `TemplateSyntaxError`

Test 6.13: Raises EntityNotFoundError for non-existent prompt ID
- Setup: Random UUID passed to activate, rollback, or render
- Expected: Raises `EntityNotFoundError`

### Module 7: ChunkingConfig and text splitter (`scripts/core/knowledge/chunking.py`)

**Unit tests (no dependencies):**

Test 7.1: Splits text into chunks of configured size
- Setup: 500 characters, chunk_size=200, overlap=0
- Expected: 3 chunks — 200, 200, 100 characters

Test 7.2: Applies overlap between chunks
- Setup: 500 characters, chunk_size=200, overlap=50
- Expected: Chunks overlap by 50 characters

Test 7.3: Returns single chunk for text smaller than chunk_size
- Setup: 100 characters, chunk_size=200
- Expected: 1 chunk with all 100 characters

Test 7.4: Handles text exactly at chunk boundary
- Setup: 400 characters, chunk_size=200, overlap=0
- Expected: 2 chunks, each 200 characters

Test 7.5: Rejects chunk_size <= 0
- Setup: chunk_size=0
- Expected: Raises ValueError

Test 7.6: Rejects overlap >= chunk_size
- Setup: chunk_size=200, overlap=200
- Expected: Raises ValueError

### Module 8: DocumentRepository (`scripts/storage/repositories/document.py`)

**Integration tests (real PostgreSQL):**

Test 8.1: Creates a Document via repository
- Setup: Valid knowledge_base_id, name, source, status
- Expected: Document row created with correct fields

Test 8.2: Fetches a Document by ID
- Expected: Returns Document with correct fields

Test 8.3: Updates Document.status
- Setup: Existing document, update status to "processing"
- Expected: status field updated

Test 8.4: Raises EntityNotFoundError for missing document
- Expected: EntityNotFoundError

### Module 9: PromptRepository.list_versions

Test 9.1: Returns all versions for agent+name (active and inactive)
- Setup: 3 versions, 2 inactive, 1 active
- Expected: Returns all 3, ordered by version

**Test execution order:**

1. Chunking (pure functions, no dependencies)
2. DocumentRepository (data layer for pipeline)
3. PromptRepository.list_versions (data layer for prompt service)
4. EmbeddingProvider (external dependency wrapper)
5. GraphValidator (consumes graph models)
6. GraphCompiler (consumes validator + langgraph)
7. KnowledgePipeline (consumes repository + embedding provider)
8. VectorSearch (consumes pgvector)
9. PromptService (consumes prompt repository + jinja2)

---

## 4. Implementation Approach

### 4.0 Decision References

| Decision | Category | Choice | Constraint | Reversibility |
| -------- | -------- | ------ | ---------- | ------------- |
| Graph validation | Architectural | Separate `GraphValidator` + `GraphCompiler` | Validation runs before compilation | Simple rollback |
| Knowledge pipeline | Architectural | Single `KnowledgePipeline` class with `EmbeddingProvider` protocol | Embedding provider is injected | Simple rollback |
| Prompt templating | Integration | Jinja2 for variable interpolation | Trusted authors only (no sandboxing) | Simple rollback |
| Embedding package | Integration | sentence-transformers (local) | No API key required | Simple rollback |
| Compiler scope | Architectural | Structural skeleton (nodes as placeholders, edges wired) | No executable node functions | Simple rollback |
| Vector index | Infrastructure | Deferred — sequential scan in Layer 2 | No migration needed | Simple rollback |

> Extracted from design document Section 3.2 Decision Cards and resolved open questions. Each decision's "Affects" field maps to components described below.

### 4.1 Service Layer Pattern

All Layer 2 services follow one pattern:
- Constructor accepts repository instances (and other dependencies like `EmbeddingProvider`)
- All data access through repository methods — no direct session or query usage in services
- Services raise domain exceptions (`EntityNotFoundError`, `GraphNotValidatedError`) not ORM exceptions
- Services are stateless — no instance-level caching

Exception: `VectorSearch` uses the session directly for pgvector cosine distance queries. The repository pattern does not support vector distance operations.

### 4.2 Graph Module

**GraphValidator** (`scripts/core/graph/validator.py`):
- Constructor: `__init__(self, graph_repo: GraphRepository)`
- `validate(graph_id: UUID) -> ValidationResult` loads graph via repository, accesses `graph.nodes` and `graph.edges` ORM relationships
- Builds an adjacency map from edge FK columns (`source_node_id`, `target_node_id`) — no `source_node`/`target_node` relationships exist on Edge
- Runs all checks and collects errors (does not short-circuit): entry node exists → exit node exists → no orphan nodes → all nodes reachable from entry (BFS) → no cycles (DFS)
- Returns `ValidationResult` containing all errors found

**GraphCompiler** (`scripts/core/graph/compiler.py`):
- Constructor: `__init__(self, validator: GraphValidator, graph_repo: GraphRepository)`
- `compile(graph_id: UUID) -> StateGraph` calls `validator.validate()` first, raises `GraphNotValidatedError` if invalid
- Maps each node to a named placeholder function in the `StateGraph`
- Wires edges using LangGraph's `add_edge` / `add_conditional_edges` API
- Sets entry point and finish point based on node types

**Domain types** (`scripts/core/graph/types.py`):
- `ValidationResult` dataclass: `is_valid: bool`, `errors: list[ValidationError]`
- `ValidationError` dataclass: `error_type: str`, `message: str`, `node_ids: list[UUID]`
- `GraphNotValidatedError(Exception)` — raised when compilation attempted on invalid graph
- Node type constants: `ENTRY = "entry"`, `EXIT = "exit"`, `ENTRY_EXIT = "entry_exit"`

### 4.3 Knowledge Module

**Chunking** (`scripts/core/knowledge/chunking.py`):
- `ChunkingConfig` dataclass: `chunk_size: int`, `chunk_overlap: int` with `__post_init__` validation (chunk_size > 0, overlap < chunk_size)
- `split_text(text: str, config: ChunkingConfig) -> list[str]` — pure function, single-pass character split with overlap

**EmbeddingProvider** protocol (`scripts/core/knowledge/embedding.py`):
- `Protocol` class with method `embed(texts: list[str]) -> list[list[float]]`
- `SentenceTransformerProvider` implementation wrapping `sentence_transformers.SentenceTransformer`
- Constructor accepts model name, default: `"all-mpnet-base-v2"` (768-dim vectors matching `DocumentChunk.embedding` column)

**KnowledgePipeline** (`scripts/core/knowledge/pipeline.py`):
- Constructor: `__init__(self, document_repo: DocumentRepository, knowledge_repo: KnowledgeRepository, embedding_provider: EmbeddingProvider, config: ChunkingConfig)`
- `ingest(document_id: UUID) -> None`:
  1. Loads Document via `document_repo.get_by_id()` — raises `EntityNotFoundError` if missing
  2. Sets `Document.status = "processing"` via `document_repo.update()`
  3. Reads file content from filesystem at `Document.source` path
  4. If content empty: sets status to "failed", raises error
  5. Splits content via `split_text()`
  6. Calls `embedding_provider.embed(chunk_texts)` — all chunks in one batch
  7. Stores chunks via `knowledge_repo.bulk_create_chunks()` with `document_id`, `content`, `embedding`, `chunk_index`
  8. Sets `Document.status = "ready"`
  9. On error after "processing": sets status to "failed", re-raises

**VectorSearch** (`scripts/core/knowledge/search.py`):
- Constructor: `__init__(self, session: Session)`
- `search(query_embedding: list[float], knowledge_base_id: UUID, limit: int = 10) -> list[DocumentChunk]`
- SQLAlchemy query: selects DocumentChunk, joins Document, filters by `knowledge_base_id` and `embedding IS NOT NULL`, orders by `DocumentChunk.embedding.cosine_distance(query_embedding)`, applies limit

### 4.4 Prompt Module

**PromptService** (`scripts/core/prompt/service.py`):
- Constructor: `__init__(self, prompt_repo: PromptRepository)`
- `create_version(agent_id: UUID, name: str, content: str, variables: list[str]) -> Prompt`:
  1. Queries existing versions via `prompt_repo.list_versions(agent_id, name)`
  2. Computes `max(v.version) + 1` or `1` if none exist
  3. Creates Prompt via `prompt_repo.create()` with computed version, `is_active=True`
- `activate(prompt_id: UUID) -> Prompt`:
  1. Loads prompt via `prompt_repo.get_by_id()` — raises `EntityNotFoundError` if missing
  2. Fetches all versions via `prompt_repo.list_versions(prompt.agent_id, prompt.name)`
  3. Sets `is_active=False` on all via `prompt_repo.update()`
  4. Sets `is_active=True` on target
- `rollback(agent_id: UUID, name: str, version: int) -> Prompt`:
  1. Fetches all versions via `prompt_repo.list_versions()`
  2. Finds target version — raises `EntityNotFoundError` if not found
  3. Delegates to `activate(target.id)`
- `render(prompt_id: UUID, variables: dict[str, Any]) -> str`:
  1. Loads prompt via `prompt_repo.get_by_id()` — raises `EntityNotFoundError` if missing
  2. Creates `jinja2.Environment(undefined=jinja2.StrictUndefined)`
  3. Compiles `prompt.content` as Jinja2 template
  4. Renders with variables — Jinja2 raises `UndefinedError` or `TemplateSyntaxError` on failure

### 4.5 Repository Additions

Two additions to the Layer 1 storage layer:

**DocumentRepository** (`scripts/storage/repositories/document.py`):
- Extends `BaseRepository` with `model = Document`
- Inherits all CRUD from base (create, get_by_id, list, update, soft_delete)
- No custom methods — base CRUD covers pipeline needs

**PromptRepository.list_versions** (added to `scripts/storage/repositories/prompt.py`):
- `list_versions(agent_id: UUID, name: str) -> list[Prompt]`
- Queries all prompts (active + inactive) for agent+name, ordered by version ascending
- Filters `deleted_at IS NULL`

---

## 5. Files Affected

### New Files

- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/scripts/core/__init__.py` — Core services package init
- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/scripts/core/graph/__init__.py` — Graph module package init (exports GraphValidator, GraphCompiler)
- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/scripts/core/graph/types.py` — ValidationResult, ValidationError dataclasses, GraphNotValidatedError exception, node type constants
- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/scripts/core/graph/validator.py` — GraphValidator class with validate(graph_id) method
- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/scripts/core/graph/compiler.py` — GraphCompiler class with compile(graph_id) method
- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/scripts/core/knowledge/__init__.py` — Knowledge module package init (exports KnowledgePipeline, VectorSearch, EmbeddingProvider)
- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/scripts/core/knowledge/chunking.py` — ChunkingConfig dataclass and split_text() function
- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/scripts/core/knowledge/embedding.py` — EmbeddingProvider protocol and SentenceTransformerProvider class
- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/scripts/core/knowledge/pipeline.py` — KnowledgePipeline class with ingest(document_id) method
- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/scripts/core/knowledge/search.py` — VectorSearch class with search() method
- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/scripts/core/prompt/__init__.py` — Prompt module package init (exports PromptService)
- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/scripts/core/prompt/service.py` — PromptService class with create_version, activate, rollback, render methods
- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/scripts/storage/repositories/document.py` — DocumentRepository extending BaseRepository with model=Document
- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/tests/unit/core/__init__.py` — Core tests package init
- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/tests/unit/core/test_graph_validator.py` — GraphValidator unit tests (tests 1.1-1.10)
- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/tests/unit/core/test_graph_compiler.py` — GraphCompiler unit tests (tests 2.1-2.4)
- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/tests/unit/core/test_chunking.py` — ChunkingConfig and split_text unit tests (tests 7.1-7.6)
- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/tests/unit/core/test_embedding.py` — SentenceTransformerProvider unit tests (tests 4.1-4.3)
- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/tests/unit/core/test_knowledge_pipeline.py` — KnowledgePipeline unit tests (tests 3.1-3.8)
- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/tests/unit/core/test_prompt_service.py` — PromptService unit tests (tests 6.1-6.13)
- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/tests/integration/test_vector_search.py` — VectorSearch integration tests (tests 5.1-5.5)
- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/tests/unit/storage/repositories/test_document.py` — DocumentRepository tests (tests 8.1-8.4)

### Modified Files

- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/scripts/storage/repositories/prompt.py` — Add `list_versions(agent_id: UUID, name: str) -> list[Prompt]` method
- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/scripts/storage/repositories/__init__.py` — Add `DocumentRepository` to exports
- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/pyproject.toml` — Add `langgraph`, `jinja2`, `sentence-transformers` to dependencies
- `/Users/ruiteimao/Documents/CLAUDE SANDBOXES/AF/tests/unit/storage/repositories/test_prompt.py` — Add test for `list_versions` (test 9.1)

---

## 6. Dependencies

### Python Packages

- `langgraph` — Graph compilation target. StateGraph API for wiring nodes and edges. Needs adding to pyproject.toml.
- `jinja2` — Prompt template interpolation with conditionals, loops, filters. Needs adding to pyproject.toml.
- `sentence-transformers` — Local embedding model (`all-mpnet-base-v2`, 768-dim). Needs adding to pyproject.toml.
- `sqlalchemy>=2.0` — Already present. Used by all repositories and VectorSearch.
- `pgvector` — Already present. Used by VectorSearch cosine distance queries.

### Environment Variables

- `DATABASE_URL` — PostgreSQL connection string. Already defined in Layer 1. Required.
- No new environment variables. sentence-transformers runs locally without API keys.

### External Services

- None. All Layer 2 services run locally. sentence-transformers downloads the model on first use (~420MB) and caches it locally.

---

## 7. Execution Plan

> **Single source of truth:** `/agentic-framework/deliver.md`
>
> Execute this plan using the delivery process defined in `/agentic-framework/deliver.md`.
> All phase definitions, entry gates, exit gates, checklists, and complete outputs are defined there.

```
Phase 1: Test Manifest     → Human approval required
Phase 2: Red State         → Human review required
Phase 3: Green State       → Human review required
Phase 4: Refactor          → Human decision required
Phase 5: Documentation     → Human sign-off required
```

**Invocation:** "Run Phase [N]" or "Execute Phase [N]: [Name]"

**Before invoking any phase:** Read `/agentic-framework/deliver.md` for the authoritative process.

---

## 8. Type Definitions

```python
# scripts/core/graph/types.py

@dataclass
class ValidationError:
    error_type: str       # "orphan_node", "missing_entry", "missing_exit", "unreachable_node", "cycle_detected"
    message: str          # Human-readable description
    node_ids: list[UUID]  # Affected nodes (empty for graph-level errors)

@dataclass
class ValidationResult:
    is_valid: bool
    errors: list[ValidationError]  # Empty when valid

class GraphNotValidatedError(Exception):
    pass

# Node type constants
ENTRY = "entry"
EXIT = "exit"
ENTRY_EXIT = "entry_exit"

# scripts/core/knowledge/chunking.py

@dataclass
class ChunkingConfig:
    chunk_size: int
    chunk_overlap: int

# scripts/core/knowledge/embedding.py

class EmbeddingProvider(Protocol):
    def embed(self, texts: list[str]) -> list[list[float]]: ...
```

---

## 9. API Contracts

N/A — Layer 2 has no HTTP API. All services consumed programmatically.

---

## Completion Criteria

- [ ] All in-scope behaviours implemented: GraphValidator, GraphCompiler, KnowledgePipeline, EmbeddingProvider, SentenceTransformerProvider, VectorSearch, PromptService, DocumentRepository, PromptRepository.list_versions, ChunkingConfig, split_text
- [ ] All 56 test scenarios passing (tests 1.1-1.10, 2.1-2.4, 3.1-3.8, 4.1-4.3, 5.1-5.5, 6.1-6.13, 7.1-7.6, 8.1-8.4, 9.1)
- [ ] Quality gates pass: `ruff check scripts/ tests/`, `mypy scripts/ tests/`, `black --check scripts/ tests/`
- [ ] Coverage thresholds met: lines 90%, branches 70% (`pytest --cov --cov-report=term-missing`)
- [ ] New dependencies installed and resolvable: `langgraph`, `jinja2`, `sentence-transformers`
- [ ] All new files under 500 lines, all functions under 75 lines

---

## Phase Summary

See `/agentic-framework/deliver.md` for the complete delivery phase summary table and all phase definitions.

---
