# Layer 2: Agent Execution Design Document

**Status**: ✅ Completed

---

## 1. Problem Statement

### 1.1 Current Situation

Layer 1 stores graph structures, knowledge documents, and prompt templates as inert data. No logic validates a graph's structure, ingests or embeds documents, searches by vector similarity, or resolves prompt template variables. The 12 domain entities and their repositories exist, but nothing operates on them.

**Evidence:**

- Graph nodes and edges store in the database without structural validation — orphan nodes, missing entry points, and cycles go undetected
- DocumentChunk embedding columns remain null — no pipeline populates them
- Prompt templates store raw text with variable placeholders — no interpolation engine resolves them
- No compilation step translates stored graph definitions into executable LangGraph StateGraphs

### 1.2 Root Cause

Layer 1 delivers data persistence, not domain logic. By design, it deferred validation, transformation, and retrieval operations to Layer 2. The models define structure; they lack the services that give them behaviour.

---

## 2. Goals & Non-Goals

### 2.1 Goals

**Primary:**

1. Validate graph structure — detect orphan nodes, missing entry/exit points, unreachable nodes, and cycles in acyclic subgraphs — with domain-specific error messages
2. Compile validated graphs to LangGraph `StateGraph` definitions
3. Ingest text documents: chunk content with configurable strategy, generate embeddings via a pluggable provider, and store vectors in DocumentChunk rows
4. Retrieve relevant document chunks by cosine similarity search
5. Manage prompt versions per agent+name — create, activate, deactivate, and rollback — with Jinja2 template interpolation

**Secondary:**

- Establish the service layer pattern (services consume repositories) for use by later layers
- Define the `EmbeddingProvider` protocol to isolate embedding model choice from pipeline logic

### 2.2 Explicitly Out of Scope

- HTTP API and routes
  - **Reason:** Deferred to Layer 4. Services are consumed programmatically; no HTTP layer needed yet.
- Frontend and UI
  - **Reason:** Deferred to Layer 3+. No user interface until backend services exist.
- End-to-end graph execution with real LLM calls
  - **Reason:** Deferred to Layer 3. Layer 2 compiles graphs; execution requires LLM integration, state management, and tool routing.
- Test runner execution
  - **Reason:** Deferred to Layer 3. Layer 2 provides no evaluation or scoring logic.
- Authentication and authorisation
  - **Reason:** Deferred to Layer 4. Single-user, local-only scope.
- Jinja2 sandboxing
  - **Reason:** Prompt authors are trusted in the current single-user scope. Sandboxing required if multi-user access is added.

### 2.3 Acceptance Criteria

- Graph validator detects orphan nodes, missing entry nodes, missing exit nodes, unreachable nodes, and cycles — each producing a specific, descriptive error message
- Graph compiler produces a LangGraph `StateGraph` from a validated graph definition
- Invalid graphs rejected by the compiler with a clear error if validation was skipped
- Knowledge pipeline ingests a document: reads content, splits into chunks, generates embeddings, and stores DocumentChunk rows with populated embedding columns
- Chunking strategy is configurable (chunk size, overlap)
- Embedding provider is an injected dependency behind a protocol interface
- Similarity search returns ranked document chunks by cosine distance, scoped to a knowledge base
- Prompt service creates new versions with auto-incrementing version numbers per agent+name
- Prompt service activates a version and deactivates all other versions for the same agent+name
- Prompt service rolls back to a previous version
- Prompt service renders a template by resolving Jinja2 variables, conditionals, and loops

---

## 3. Proposed Solution

### 3.1 Overview

Layer 2 adds three independent service modules on top of the Layer 1 data foundation. Each module operates on existing models through the repository pattern established in Layer 1.

The graph module provides a `GraphValidator` that checks structural integrity and a `GraphCompiler` that translates validated graphs into LangGraph `StateGraph` definitions. Validation runs first; compilation refuses unvalidated graphs.

The knowledge module provides a `KnowledgePipeline` that ingests documents end-to-end — reading content, splitting into chunks, generating embeddings via a pluggable `EmbeddingProvider`, and storing the results. A separate `VectorSearch` class queries pgvector for similar chunks by cosine distance.

The prompt module provides a `PromptService` that wraps the existing `PromptRepository` with version management (create, activate, deactivate, rollback) and Jinja2 template resolution.

All three modules share two patterns: constructor-injected repository dependencies and no direct database access outside repositories.

### 3.2 Key Design Decisions

#### Decision 1: Graph Validation — Separate validator and compiler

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

#### Decision 2: Knowledge Pipeline — Single-class with pluggable embeddings

**Category:** Architectural
**Choice:** One `KnowledgePipeline` class with `ingest(document_id)`. Embedding generation behind an `EmbeddingProvider` protocol. Async allowed for embedding calls.
**Rationale:** One entry point covers the current need. The embedding interface is the only extension point required.

**Rejected:**

- Pipeline-as-steps: unnecessary abstraction boundaries for a three-step process
- Event-driven: operational overhead (event bus, handlers) without concurrent consumers

**Plan Handoff:**

- **Affects:** `scripts/core/knowledge/`
- **Constraint:** Embedding provider is an injected dependency
- **Reversibility:** Simple rollback

#### Decision 3: Prompt Templating — Jinja2

**Category:** Integration
**Choice:** Jinja2 for variable interpolation in prompt templates
**Rationale:** Supports conditionals, loops, and filters. Agent prompts benefit from dynamic sections (e.g. include retrieval context when available). Lightweight dependency, well-maintained.

**Rejected:**

- Python string formatting: too limited for real-world prompt templates

**Plan Handoff:**

- **Affects:** `scripts/core/prompt/`
- **Constraint:** Trusted authors only (no sandboxing)
- **Reversibility:** Simple rollback

---

### 3.3 Architecture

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
3. Validator runs structural checks, returns a validation result with errors or success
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

**Integration Points:**

- Layer 1 repositories
  - **Interface:** Constructor-injected repository instances
  - **Contract:** All data access through repository CRUD methods; no direct session or query usage in services
- LangGraph
  - **Interface:** `StateGraph` API for graph compilation
  - **Contract:** Compiler produces a valid `StateGraph` that LangGraph can execute (execution itself deferred to Layer 3)
- pgvector
  - **Interface:** Cosine distance operator via SQLAlchemy query
  - **Contract:** `VectorSearch` queries use pgvector's `<=>` operator with `LIMIT` for bounded results
- Jinja2
  - **Interface:** `jinja2.Template` for template rendering
  - **Contract:** Templates render with provided variables; undefined variables raise `UndefinedError`

---

### 3.4 Data Model

**New Entities:**

No new database tables. All Layer 2 data fits existing Layer 1 models.

The following non-persisted types support service logic:

```python
# Conceptual structure — implementation details in planning doc

class ValidationResult:
    is_valid: bool
    errors: list[ValidationError]  # Empty when valid

class ValidationError:
    error_type: str   # "orphan_node", "missing_entry", "missing_exit", "unreachable_node", "cycle_detected"
    message: str      # Human-readable description
    node_ids: list[UUID]  # Affected nodes (empty for graph-level errors)

class ChunkingConfig:
    chunk_size: int       # Characters per chunk
    chunk_overlap: int    # Overlap between consecutive chunks
```

**Modified Entities:**

- No schema changes. Existing columns and relationships remain unchanged.
- `DocumentChunk.embedding` — currently nullable, populated by the knowledge pipeline during ingestion
- `Document.status` — transitions through `pending → processing → ready / failed` during ingestion (column already exists)

**State Requirements:**

- Validation results are transient — computed per call, not persisted
- Compiled `StateGraph` objects are transient — produced on demand, not cached
- Document ingestion state persists via `Document.status` and `DocumentChunk` rows
- Prompt version state persists via `Prompt.is_active` and `Prompt.version` columns

---

### 3.5 User Experience

N/A — Layer 2 has no user-facing interface. All services are consumed programmatically by later layers.

**User Journey:**

1. N/A — no direct user interaction in this layer

**UI/UX Changes:**

- N/A — no frontend or API in scope

---

### 3.6 Error Handling & Edge Cases

**Error Scenarios:**

| Error Condition | Expected Behaviour | User Experience |
|---|---|---|
| Graph has no entry node | Validator returns `ValidationError` with type `missing_entry` and lists the graph ID | N/A — programmatic consumer receives typed result |
| Graph has no exit node | Validator returns `ValidationError` with type `missing_exit` | N/A — typed result |
| Graph contains orphan nodes (no incoming or outgoing edges) | Validator returns `ValidationError` with type `orphan_node` listing affected node IDs | N/A — typed result |
| Graph contains unreachable nodes from entry | Validator returns `ValidationError` with type `unreachable_node` listing affected node IDs | N/A — typed result |
| Graph contains a cycle in an acyclic subgraph | Validator returns `ValidationError` with type `cycle_detected` listing nodes in the cycle | N/A — typed result |
| Compilation attempted on unvalidated graph | Compiler raises a domain exception refusing to compile | N/A — caller must validate first |
| Document not found during ingestion | Pipeline raises `EntityNotFoundError` | N/A — caller handles missing document |
| Embedding provider fails (network error, rate limit) | Pipeline sets `Document.status` to `failed` and raises the provider error | N/A — caller retries or reports failure |
| Document has empty content | Pipeline sets `Document.status` to `failed` — no chunks to create | N/A — caller receives error |
| Prompt template references undefined variable | Jinja2 raises `UndefinedError` during render | N/A — caller receives error identifying the missing variable |
| Rollback to non-existent version | `PromptService` raises `EntityNotFoundError` | N/A — caller handles missing version |
| Activate an already-active prompt version | Idempotent — no state change | N/A — no visible effect |

**Edge Cases:**

- Graph with a single node (entry = exit)
  - **Handling:** Valid if the node has both entry and exit types. Validator accepts it.
- Graph with conditional edges where all conditions lead to the same target
  - **Handling:** Valid. Validator checks structure, not condition logic. Redundant routing is a design choice, not an error.
- Document with content smaller than chunk size
  - **Handling:** Pipeline creates one chunk containing the full document text.
- Document with content exactly at chunk boundary
  - **Handling:** No partial chunk created. Chunking produces clean splits.
- Prompt with zero variables
  - **Handling:** Valid. `render()` returns the template content unchanged.
- Prompt with Jinja2 syntax errors in content
  - **Handling:** Jinja2 raises `TemplateSyntaxError` during render. The `PromptService` surfaces the error to the caller.
- Similarity search on a knowledge base with no embedded chunks
  - **Handling:** Returns an empty result list.
- Similarity search with a query that produces a zero vector
  - **Handling:** Cosine distance is undefined for zero vectors. The embedding provider is responsible for producing non-zero vectors; if it fails, the search returns no results.

---

### 3.7 Security & Privacy

**Security Considerations:**

- Jinja2 template injection
  - **Mitigation:** Prompt authors are trusted (single-user, local application). No sandboxing in Layer 2. If multi-user access is added in Layer 4, switch to `jinja2.sandbox.SandboxedEnvironment`.
- Embedding provider API keys
  - **Mitigation:** Read from environment variables, never stored in the database or logged. The `EmbeddingProvider` protocol does not expose credentials.
- SQL injection via service parameters
  - **Mitigation:** All database access through Layer 1 repositories, which use SQLAlchemy parameterised queries. No raw SQL in service code.

**Privacy Implications:**

- Document content stored as plain text in DocumentChunk rows
  - **Approach:** Same as Layer 1 — data stored as provided. Encryption at rest deferred to infrastructure configuration.
- Embedding vectors derived from document content
  - **Approach:** Vectors are mathematical representations, not human-readable. However, they encode semantic meaning and should be treated with the same access controls as the source documents.

---

### 3.8 Performance Mitigations

**Data Model Efficiency:**

- pgvector cosine distance index on `DocumentChunk.embedding` — accelerates similarity queries without sequential scan
- No new indexes beyond what Layer 1 established — existing FK indexes cover all service query patterns

**Query & Data Access Patterns:**

- Embedding calls batched per document (all chunks in one `embed()` call) to reduce round-trips to the provider
- `VectorSearch` accepts a `limit` parameter for bounded result sets — no unbounded vector scans
- Graph validator loads nodes and edges in two queries (one per entity), not one query per node

**Caching Strategy:**

- N/A — no caching in Layer 2. Validation and compilation are fast in-memory operations. Embedding calls hit an external provider and should not be cached without understanding invalidation semantics. Caching added when profiling shows a bottleneck.

**Algorithmic Choices:**

- Graph validation: cycle detection via depth-first search — O(V + E) where V is nodes and E is edges
- Graph reachability: BFS/DFS from entry node — O(V + E)
- Text chunking: single-pass character split with overlap — O(n) where n is document length
- Similarity search: pgvector handles the vector comparison — bounded by `LIMIT`

**Explicitly Not Optimising:**

- Embedding result caching — premature without usage patterns. Re-embedding on re-ingestion is acceptable for the current document scale.
- Compiled StateGraph caching — compilation is fast; caching adds invalidation complexity for no measured benefit.
- Parallel chunk embedding — single batch call suffices. Parallel batching adds complexity for a single-user tool.

---

## 4. Dependencies & Constraints

### 4.1 External Dependencies

- langgraph
  - **Purpose:** Compilation target — `StateGraph` API for graph definitions
- jinja2
  - **Purpose:** Template interpolation for prompt rendering
- Embedding model package (TBD — isolated behind `EmbeddingProvider` protocol)
  - **Purpose:** Vector generation for document chunks
- All Layer 1 dependencies (SQLAlchemy, Alembic, psycopg2, pgvector, pytest, ruff, mypy, black)
  - **Purpose:** Unchanged from Layer 1 — ORM, migrations, driver, vector support, tooling

### 4.2 Technical Constraints

- Synchronous code except `EmbeddingProvider.embed()` which may be async
  - **Impact:** Services use synchronous repository calls. The embedding provider is the only async boundary, contained behind the protocol interface.
- Existing Layer 1 models unchanged — no new columns, no removed columns, no modified relationships
  - **Impact:** Services operate on existing schema. No Alembic migrations in Layer 2.
- Constructor-injected dependencies for all services
  - **Impact:** Same pattern as Layer 1 repositories. Enables test isolation via mock or stub injection.
- Graph validation errors are domain types, not raw LangGraph errors
  - **Impact:** Validator returns `ValidationResult` with typed errors. Compiler raises domain exceptions, not LangGraph exceptions.
- Jinja2 runs without sandboxing
  - **Impact:** Prompt authors can execute arbitrary Python via template expressions. Acceptable for single-user scope; requires sandboxing if multi-user access is added.
- Files ≤ 500 lines, functions ≤ 75 lines
  - **Impact:** Each service class lives in its own file under `scripts/core/[module]/`.

### 4.3 Compatibility Requirements

- Layer 1 repository interface
  - **Requirement:** Services consume repositories through their existing public methods. No changes to repository signatures.
  - **Reason:** Layer 1 is complete and tested. Services build on top, not alongside.
- Layer 1 model instances
  - **Requirement:** Services accept and return Layer 1 ORM model instances. No wrapper types or DTOs.
  - **Reason:** Same pattern as Layer 1 — domain dataclasses evaluated when a clear need emerges.

---

## 5. Testing Strategy Principles

### 5.1 Testability Requirements

- All services accept dependencies via constructor injection — enables stub/mock repositories and embedding providers in tests
- `GraphValidator` produces a `ValidationResult` dataclass — assertions check typed fields, not string parsing
- `EmbeddingProvider` is a protocol — tests inject a deterministic stub that returns fixed vectors
- `KnowledgePipeline` operates through the repository — tests verify database state after ingestion
- `PromptService` renders templates to strings — assertions compare rendered output against expected text
- `VectorSearch` queries pgvector — integration tests require a real PostgreSQL instance with pgvector

### 5.2 Test Coverage Areas

**Functional:**

- Graph validator detects each error type (orphan node, missing entry, missing exit, unreachable node, cycle) independently
- Graph validator accepts valid graphs with various topologies (linear, branching, single-node)
- Graph compiler produces a `StateGraph` from a validated graph
- Graph compiler rejects unvalidated graphs
- Knowledge pipeline ingests a document and creates DocumentChunk rows with embeddings
- Knowledge pipeline sets Document.status through the correct state transitions
- Chunking splits text according to configured chunk size and overlap
- Vector search returns chunks ranked by cosine similarity
- Prompt service creates versions with correct auto-incrementing version numbers
- Prompt service activates/deactivates versions correctly
- Prompt service rollback restores a previous version
- Prompt service renders Jinja2 templates with variables, conditionals, and loops

**Non-Functional:**

- Services handle missing entities (deleted or non-existent IDs) with domain exceptions
- Embedding provider failure sets Document.status to failed

**Integration:**

- Knowledge pipeline end-to-end: ingest document → chunks stored with embeddings → similarity search retrieves them
- Prompt service end-to-end: create version → activate → render with variables
- Graph module end-to-end: create graph with nodes/edges → validate → compile to StateGraph

### 5.3 Test Data Requirements

- Graph fixtures: valid linear graph, branching graph, graph with cycles, graph with orphan nodes, graph with no entry, graph with no exit, single-node graph
- Knowledge fixtures: document with multi-chunk content, document with single-chunk content, document with empty content
- Prompt fixtures: template with variables, template with conditionals, template with loops, template with no variables, template with syntax errors
- Stub `EmbeddingProvider` that returns deterministic vectors of dimension 768
- Layer 1 test fixtures (Agent, Graph, Node, Edge, KnowledgeBase, Document, Prompt) reused from existing test infrastructure

---

## 6. Migration

### 6.1 Migration Requirements

N/A — Layer 2 adds service logic on top of existing Layer 1 schema. No schema changes, no data migrations, no feature transitions.

**Data Migration:**

- N/A — no new tables or columns. Existing DocumentChunk.embedding and Document.status columns are populated by new service code, not by migration scripts.

**Feature Migration:**

- N/A — no existing services to replace. Layer 2 introduces new capabilities.

---

## 7. Open Questions

All resolved during planning.

- **Q1:** Which embedding model package should the first `EmbeddingProvider` implementation use?
  - **Answer:** sentence-transformers. Local model, no API key required. The `EmbeddingProvider` protocol isolates this choice for future replacement.

- **Q2:** Should `VectorSearch` require a pgvector index on the embedding column, or defer index creation?
  - **Answer:** Defer. Sequential scan acceptable for Layer 2's dataset scale. Index added via migration when profiling shows a bottleneck — no code changes needed.

- **Q3:** Should the `GraphCompiler` produce a fully executable `StateGraph` or a structural skeleton?
  - **Answer:** Structural skeleton. Nodes mapped to named placeholders, edges wired. Proves compilation logic without requiring LLM implementations. Aligns with Layer 2's scope (no end-to-end execution).

---

## 8. References

**Related Documents:**

- Decisions document: `planning/layer2-agent-execution-decisions.md`
- Planning document: `planning/layer2-agent-execution-plan.md` (created after design approval)
- Test manifest: `planning/layer2-agent-execution-tests.md` (created during planning)
- Layer 1 design: `planning/layer1-foundation-design.md`
- Project overview: `CLAUDE.md`

**External Resources:**

- LangGraph documentation — StateGraph API
- Jinja2 documentation — template design and sandboxing
- pgvector GitHub repository — cosine distance operators and indexing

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

**Approved by:** User
**Next step:** Create planning document using `write-plan.md` skill

---

## 9. Planning Revisions

Design validation against the codebase revealed these gaps, addressed during planning:

1. **Document has no `content` column.** Document stores `source` (file path). The pipeline reads file content from the filesystem, chunks it, and stores text in `DocumentChunk.content`. Design data flow description updated: "reads content" means reads from filesystem via `Document.source`.

2. **Repository gaps for Layer 2 services.** Layer 1 repositories lack methods the services need:
   - `KnowledgeRepository` operates on `KnowledgeBase`, not `Document`. A `DocumentRepository` is needed for Document CRUD and status updates.
   - `PromptRepository` lacks `list_versions(agent_id, name)` for finding inactive versions during rollback.
   - `GraphRepository` relies on ORM relationship loading for nodes/edges — acceptable, but services must ensure relationships are loaded.

3. **Edge model lacks `source_node`/`target_node` relationships.** Only FK columns exist. The graph validator loads all nodes for a graph separately and builds an adjacency map from edge FK values.

4. **`Node.node_type` is a free-form string.** The validator defines recognised types ("entry", "exit", "llm_call", etc.) in application constants. Database schema unchanged.

5. **`scripts/core/` directory does not exist.** Created during Layer 2 delivery with `__init__.py` files for each service module.

---

## 10. Implementation Notes

Layer 2 delivered all planned services with minimal deviations. 112 tests pass (56 Layer 2 + 56 Layer 1). Coverage exceeds 90%.

### Deviations from Design

1. **GraphCompiler conditional detection:** Uses `edge.edge_type == "conditional"` to identify conditional edges, then reads `edge.condition` for the routing key. The design described condition-based routing but did not specify the detection mechanism.

2. **PromptRepository bonus method:** `list_active(agent_id, name)` added alongside the planned `list_versions()`. Useful for targeted active-version lookup during activation logic.

3. **KnowledgePipeline file reading:** Uses `Path.read_text()` rather than a custom file handler. Simpler and sufficient for the single-user scope.

### Patterns Established

- **Constructor injection:** All services accept repository and provider dependencies via `__init__`.
- **Domain exceptions:** Services raise `EntityNotFoundError` and `GraphNotValidatedError`, not ORM exceptions.
- **Stateless services:** No instance-level caching or mutable state.
- **Batch operations:** Embedding and chunk storage use single-call batch APIs.
- **Static validation methods:** `GraphValidator` separates each structural check into a static method.
- **Closure-based placeholders:** `GraphCompiler` generates LangGraph node functions via closures.

### Limitations

- No pgvector index on `DocumentChunk.embedding` — sequential scan acceptable at current scale.
- No Jinja2 sandboxing — trusted single-user scope.
- Graph compilation produces structural skeletons only — no executable node logic.
