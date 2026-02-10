# Layer 2: Agent Execution — Decisions

**Status**: In Progress

---

## Understanding Summary

**Problem:** Layer 1 stores graph, knowledge, and prompt data but provides no validation, compilation, ingestion, embedding, retrieval, or variable resolution. The models are inert — no service logic exists to operate on them.

**Acceptance Criteria:**

- [ ] Graph service validates structure (cycles, orphan nodes, missing entry/exit) and compiles to a LangGraph-compatible definition
- [ ] Invalid graphs produce clear, specific error messages
- [ ] Knowledge pipeline accepts text documents, chunks with configurable strategy, generates embeddings via pluggable provider, and stores chunks with vectors
- [ ] Similarity search retrieves relevant chunks by vector distance
- [ ] Prompt service resolves version history per agent+name, interpolates variables into templates, and manages active/inactive versions with rollback

**Out of Scope:**

- HTTP API/routes (Layer 4)
- Frontend/UI (Layer 3+)
- Test runner execution (Layer 3)
- Authentication (Layer 4)
- End-to-end graph execution with real LLM calls (Layer 3)

**Constraints:**

- Synchronous code except embedding pipeline (async allowed)
- Repository pattern for all data access
- Existing Layer 1 models: extend only, no breaking changes
- Same tooling: pytest, ruff, mypy, black, coverage 90/90/70
- All dependencies via uv + pyproject.toml

---

## Approach Evaluation

### Module 1: Graph Designer Backend

**Chosen:** Approach A — Validation-first service. A `GraphValidator` checks structural rules (cycles, orphan nodes, missing entry/exit), then a separate `GraphCompiler` transforms the validated model into a LangGraph `StateGraph` definition.

**Impact Assessment:**

| Criterion | Assessment |
|-----------|-----------|
| Complexity | 2 new files (validator, compiler), ~4-6 new classes |
| Breaking changes | None — extends existing models |
| Pattern alignment | Follows Layer 1 service separation |
| Reversibility | Simple rollback |
| New dependencies | langgraph (external) |

- **Does better:** Clear error messages — validation before compilation maps errors to domain concepts (orphan node, missing entry) rather than LangGraph internals
- **Does worse:** Two-step process adds a class that direct LangGraph compilation avoids
- **Key assumption:** LangGraph's `StateGraph` API is stable enough to compile against

**Runner-up rejected:** LangGraph-native validation (Approach C) — LangGraph error messages are generic. We need domain-specific errors mapping to our graph model concepts.

### Module 2: Knowledge Base Pipeline

**Chosen:** Approach C — Single-class pipeline. One `KnowledgePipeline` class handles chunking, embedding, and storage in a single `ingest(document_id)` method. The embedding provider is pluggable behind an interface.

**Impact Assessment:**

| Criterion | Assessment |
|-----------|-----------|
| Complexity | 1 pipeline class, 1 embedding provider interface, 1 vector search class |
| Breaking changes | None — populates existing DocumentChunk rows |
| Pattern alignment | Follows YAGNI — one entry point |
| Reversibility | Simple rollback |
| New dependencies | sentence-transformers or similar (external), async embedding support |

- **Does better:** Simplest entry point — `pipeline.ingest(document_id)` does everything
- **Does worse:** Harder to retry individual steps if one fails mid-pipeline
- **Key assumption:** Documents are small enough that chunking + embedding in a single pass is acceptable

**Runner-up rejected:** Pipeline-as-steps (Approach A) — extra abstractions add complexity without current need. The embedding provider interface gives pluggability without splitting the pipeline.

### Module 3: Prompt Management

**Chosen:** Approach B — Jinja2 template engine. A `PromptService` wraps the existing `PromptRepository`, adding version management (create, activate, deactivate, rollback) and Jinja2-based variable interpolation with conditionals, loops, and filters.

**Impact Assessment:**

| Criterion | Assessment |
|-----------|-----------|
| Complexity | 1 service class, Jinja2 integration |
| Breaking changes | None — extends existing Prompt model usage |
| Pattern alignment | Follows existing repository + service pattern |
| Reversibility | Simple rollback |
| New dependencies | jinja2 (external, lightweight) |

- **Does better:** Supports conditionals, loops, filters in prompts — more expressive than string formatting
- **Does worse:** Jinja2 is a security surface if prompts come from untrusted sources (template injection)
- **Key assumption:** Prompt authors are trusted (single-user, local application). Jinja2 sandboxing not needed in Layer 2.

**Runner-up rejected:** Simple string formatting (Approach A) — prompt templates benefit from conditionals and loops for real-world agent prompts.

### Devil's Advocate Check

The strongest argument against Approach A (graph validation) is that LangGraph's API may change, making our compiler brittle. Mitigation: the compiler is a thin translation layer, and LangGraph is the confirmed framework for this project.

---

## Design Sections

### Section 1: Problem & Goals

Layer 1 delivered 12 domain entities with CRUD repositories. These store graph structures, knowledge documents, and prompt templates as inert data. No logic exists to validate a graph's structure, ingest and embed documents, search by similarity, or resolve prompt variables.

Layer 2 adds three independent services on top of the Layer 1 foundation:

**Goals:**

1. **Graph Designer backend** — validate graph structure (cycles, orphan nodes, missing entry/exit points) and compile validated graphs to LangGraph `StateGraph` definitions
2. **Knowledge Base pipeline** — accept text documents, chunk them with configurable strategy, generate embeddings via a pluggable provider, store vectors, and retrieve by similarity search
3. **Prompt management** — manage prompt version history per agent+name, interpolate variables via Jinja2 templates, and support activate/deactivate/rollback operations

**Success** means each service works independently with full test coverage. No service depends on another. No HTTP layer, no UI, no end-to-end execution.

### Section 2: Solution & Decisions

**Decision 1: Graph Validation — Separate validator and compiler**

**Category:** Architectural
**Choice:** `GraphValidator` validates structure, `GraphCompiler` translates to LangGraph
**Rationale:** Separating validation from compilation produces domain-specific error messages (orphan node, missing entry) rather than opaque LangGraph errors. Validation rules are testable without LangGraph as a dependency.

**Rejected:**

- LangGraph-native validation: error messages too generic for a builder tool
- Schema-driven validation: adds a redundant intermediate representation

**Plan Handoff:**

- **Affects:** `scripts/core/graph/`
- **Constraint:** Validation runs before compilation
- **Reversibility:** Simple rollback

**Decision 2: Knowledge Pipeline — Single-class with pluggable embeddings**

**Category:** Architectural
**Choice:** One `KnowledgePipeline` class with `ingest(document_id)`. Embedding generation behind an `EmbeddingProvider` protocol. Async allowed for embedding calls.
**Rationale:** YAGNI — one entry point covers the current need. The embedding interface is the only extension point required.

**Rejected:**

- Pipeline-as-steps: unnecessary abstraction boundaries for a three-step process
- Event-driven: operational overhead (event bus, handlers) without concurrent consumers

**Plan Handoff:**

- **Affects:** `scripts/core/knowledge/`
- **Constraint:** Embedding provider is an injected dependency
- **Reversibility:** Simple rollback

**Decision 3: Prompt Templating — Jinja2**

**Category:** Integration
**Choice:** Jinja2 for variable interpolation in prompt templates
**Rationale:** Supports conditionals, loops, and filters. Agent prompts benefit from dynamic sections (e.g. include retrieval context when available). Lightweight dependency, well-maintained.

**Rejected:**

- Python string formatting: too limited for real-world prompt templates

**Plan Handoff:**

- **Affects:** `scripts/core/prompt/`
- **Constraint:** Trusted authors only (no sandboxing)
- **Reversibility:** Simple rollback

### Section 3: Architecture & Data

**Components:**

| Component | Responsibility | Dependencies |
|-----------|---------------|-------------|
| `GraphValidator` | Validates graph structure — checks for entry/exit nodes, orphan nodes, unreachable nodes, cycles in acyclic subgraphs | `GraphRepository`, Graph/Node/Edge models |
| `GraphCompiler` | Translates validated graph to LangGraph `StateGraph` definition | `GraphValidator`, langgraph |
| `KnowledgePipeline` | Ingests document: reads content, chunks text, generates embeddings, stores chunks | `KnowledgeRepository`, `EmbeddingProvider` |
| `EmbeddingProvider` (protocol) | Abstract interface for embedding generation — `embed(texts) -> vectors` | None (implementations wrap specific models) |
| `VectorSearch` | Queries pgvector for similar chunks by cosine distance | `KnowledgeRepository`, pgvector |
| `PromptService` | Version management (create, activate, rollback) and Jinja2 template resolution | `PromptRepository`, jinja2 |

**Data Flow — Graph:**

1. Caller passes a graph ID to `GraphValidator.validate(graph_id)`
2. Validator loads the graph with nodes and edges from the repository
3. Validator runs structural checks, returns validation result with errors or success
4. On success, `GraphCompiler.compile(graph_id)` produces a LangGraph `StateGraph`

**Data Flow — Knowledge:**

1. Caller passes a document ID to `KnowledgePipeline.ingest(document_id)`
2. Pipeline loads the document, reads its content, splits into chunks
3. Pipeline calls `EmbeddingProvider.embed(chunk_texts)` to generate vectors
4. Pipeline stores `DocumentChunk` rows with embeddings via the repository
5. `VectorSearch.search(query, knowledge_base_id, limit)` returns ranked chunks

**Data Flow — Prompt:**

1. `PromptService.create_version(agent_id, name, content, variables)` creates a new version, auto-incrementing the version number
2. `PromptService.activate(prompt_id)` deactivates other versions for the same agent+name, activates the target
3. `PromptService.rollback(agent_id, name, version)` activates a previous version
4. `PromptService.render(prompt_id, variables)` resolves Jinja2 template with provided variables

**Data Model Changes:**

No new tables. All data fits existing Layer 1 models. The `DocumentChunk.embedding` column (currently nullable) gets populated by the pipeline. The `Document.status` field transitions through `pending → processing → ready / failed` during ingestion.

### Section 4: Constraints

**Dependencies (new):**

| Package | Purpose | Type |
|---------|---------|------|
| `langgraph` | Graph compilation target — `StateGraph` API | Runtime |
| `jinja2` | Prompt template interpolation | Runtime |
| Embedding model package (TBD) | Vector generation for document chunks | Runtime |

The embedding package choice (sentence-transformers, openai, or similar) is an open question — the `EmbeddingProvider` protocol isolates this decision.

**Technical Constraints:**

- Synchronous everywhere except `EmbeddingProvider.embed()` which may be async
- Existing Layer 1 models unchanged — no new columns, no removed columns, no modified relationships
- All services accept repository instances via constructor injection (same pattern as Layer 1)
- Graph validation errors are domain exceptions, not raw LangGraph errors
- Jinja2 runs without sandboxing — prompt authors are trusted

**Performance Mitigations:**

- Embedding calls batched per document (all chunks in one call) to reduce round-trips
- `VectorSearch` uses pgvector's cosine distance operator with `LIMIT` for bounded queries
- No caching — premature without profiling data

**Security:**

- Jinja2 template injection: mitigated by trusted-author constraint. If multi-user access is added (Layer 4), sandboxing becomes required.
- Embedding provider API keys: read from environment variables, never stored in database
