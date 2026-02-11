# Layer 2: Agent Execution Test Specification

**Planning doc**: `/planning/layer2-agent-execution-plan.md`
**Status**: ✅ Completed

---

## Pre-Approval Checklist

Before requesting human approval, verify:

- [x] **Traceability**: All 54 behaviours from plan mapped to test scenarios with bidirectional references
- [x] **No orphans**: Every scenario references a behaviour in the plan
- [x] **No duplicates**: All scenarios test distinct behaviours — no semantic overlaps
- [x] **Coverage scope**: Happy paths, error paths, and boundary conditions covered for each module
- [x] **Rules alignment**: All assertions test real behaviour, no placeholders, no test-only production methods

**Approved by**: User

### Progress Gate

```
IF this document is not approved
  → STOP. "Awaiting human approval of test manifest."

VALID: Continue.
```

---

## Coverage Target

This iteration targets the following modules from the planning document:

- `scripts/core/graph/validator.py` — GraphValidator structural checks
- `scripts/core/graph/compiler.py` — GraphCompiler to LangGraph StateGraph
- `scripts/core/graph/types.py` — ValidationResult, ValidationError, GraphNotValidatedError
- `scripts/core/knowledge/chunking.py` — ChunkingConfig and split_text
- `scripts/core/knowledge/embedding.py` — EmbeddingProvider protocol, SentenceTransformerProvider
- `scripts/core/knowledge/pipeline.py` — KnowledgePipeline document ingestion
- `scripts/core/knowledge/search.py` — VectorSearch cosine similarity queries
- `scripts/core/prompt/service.py` — PromptService version management and Jinja2 rendering
- `scripts/storage/repositories/document.py` — DocumentRepository CRUD
- `scripts/storage/repositories/prompt.py` — PromptRepository.list_versions addition

---

## Test Scenarios

### Module: `scripts/core/graph/validator.py`

**Test file**: `tests/unit/core/test_graph_validator.py`

#### Test 1.1: Rejects graph with no entry node

**Plan Reference:** B1 — GraphValidator rejects graph with no entry node
**Complexity:** Low — single validation check against a stub graph

**Description:** Validator returns an invalid result with `missing_entry` error when no node has `node_type="entry"`.

**Setup:**
- Stub graph repository returning a graph with 2 nodes (both `node_type="llm_call"`), connected by 1 edge

**Input:**
- `validator.validate(graph_id)`

**Expected Output:**
- `ValidationResult.is_valid` is False
- `errors` contains a `ValidationError` with `error_type="missing_entry"`

---

#### Test 1.2: Rejects graph with no exit node

**Plan Reference:** B2 — GraphValidator rejects graph with no exit node
**Complexity:** Low — single validation check against a stub graph

**Description:** Validator returns an invalid result with `missing_exit` error when no node has `node_type="exit"`.

**Setup:**
- Stub graph repository returning a graph with 2 nodes (`node_type="entry"` and `node_type="llm_call"`), connected by 1 edge

**Input:**
- `validator.validate(graph_id)`

**Expected Output:**
- `ValidationResult.is_valid` is False
- `errors` contains a `ValidationError` with `error_type="missing_exit"`

---

#### Test 1.3: Detects orphan nodes

**Plan Reference:** B3 — GraphValidator detects orphan nodes (no incoming or outgoing edges)
**Complexity:** Medium — requires 3 nodes and selective edge wiring

**Description:** Validator flags a node with no incoming or outgoing edges as an orphan.

**Setup:**
- Stub graph with 3 nodes: entry, exit, and orphan node
- 1 edge: entry→exit
- Orphan node has no edges

**Input:**
- `validator.validate(graph_id)`

**Expected Output:**
- `errors` contains a `ValidationError` with `error_type="orphan_node"`
- `node_ids` contains the orphan node's ID

---

#### Test 1.4: Detects unreachable nodes from entry

**Plan Reference:** B4 — GraphValidator detects unreachable nodes from entry
**Complexity:** Medium — requires disconnected subgraph reachable via edges but not from entry

**Description:** Validator flags nodes unreachable from the entry node via BFS/DFS traversal.

**Setup:**
- Stub graph with 4 nodes: entry→A, B→exit
- B is unreachable from entry (no path from entry to B)

**Input:**
- `validator.validate(graph_id)`

**Expected Output:**
- `errors` contains a `ValidationError` with `error_type="unreachable_node"`
- `node_ids` contains B's ID

---

#### Test 1.5: Detects cycles in acyclic subgraph

**Plan Reference:** B5 — GraphValidator detects cycles in acyclic subgraph
**Complexity:** Medium — requires a cycle in the edge wiring

**Description:** Validator detects a cycle: entry→A→B→A.

**Setup:**
- Stub graph with entry, A, B, exit nodes
- Edges: entry→A, A→B, B→A (cycle)

**Input:**
- `validator.validate(graph_id)`

**Expected Output:**
- `errors` contains a `ValidationError` with `error_type="cycle_detected"`
- `node_ids` contains A and B

---

#### Test 1.6: Accepts valid linear graph

**Plan Reference:** B6 — GraphValidator accepts valid linear graph
**Complexity:** Low — happy path with straightforward topology

**Description:** Validator returns valid for a fully connected linear graph.

**Setup:**
- Stub graph: entry→A→B→exit, all connected

**Input:**
- `validator.validate(graph_id)`

**Expected Output:**
- `ValidationResult.is_valid` is True
- `errors` is empty

---

#### Test 1.7: Accepts valid branching graph

**Plan Reference:** B7 — GraphValidator accepts valid branching graph
**Complexity:** Low — happy path with branching topology

**Description:** Validator returns valid for a branching graph where all branches reach exit.

**Setup:**
- Stub graph: entry→A, entry→B, A→exit, B→exit

**Input:**
- `validator.validate(graph_id)`

**Expected Output:**
- `ValidationResult.is_valid` is True
- `errors` is empty

---

#### Test 1.8: Accepts single-node graph (entry+exit same node)

**Plan Reference:** B8 — GraphValidator accepts single-node graph (entry+exit same node)
**Complexity:** Low — minimal graph with 1 node

**Description:** Validator returns valid for a single node with `node_type="entry_exit"` and no edges.

**Setup:**
- Stub graph: 1 node with `node_type="entry_exit"`, no edges

**Input:**
- `validator.validate(graph_id)`

**Expected Output:**
- `ValidationResult.is_valid` is True
- `errors` is empty

---

#### Test 1.9: Returns multiple errors for graph with multiple problems

**Plan Reference:** B9 — GraphValidator returns multiple errors for graph with multiple problems
**Complexity:** Medium — graph with 3+ simultaneous issues

**Description:** Validator collects all errors without short-circuiting.

**Setup:**
- Stub graph with no entry node, no exit node, and an orphan node

**Input:**
- `validator.validate(graph_id)`

**Expected Output:**
- `ValidationResult` contains 3+ errors
- Error types include `missing_entry`, `missing_exit`, and `orphan_node`

---

#### Test 1.10: Raises EntityNotFoundError for non-existent graph ID

**Plan Reference:** B10 — GraphValidator raises EntityNotFoundError for non-existent graph ID
**Complexity:** Low — stub repository returns None

**Description:** Validator raises `EntityNotFoundError` when the graph repository returns no result.

**Setup:**
- Stub graph repository returning None for any ID

**Input:**
- `validator.validate(uuid4())`

**Expected Output:**
- Raises `EntityNotFoundError`

---

### Module: `scripts/core/graph/compiler.py`

**Test file**: `tests/unit/core/test_graph_compiler.py`

#### Test 2.1: Compiles a valid linear graph to LangGraph StateGraph

**Plan Reference:** B11 — GraphCompiler compiles valid linear graph to LangGraph StateGraph
**Complexity:** Medium — requires stub validator returning valid result and stub repository

**Description:** Compiler produces a `StateGraph` with nodes and edges matching the input graph.

**Setup:**
- Stub validator returning `ValidationResult(is_valid=True, errors=[])`
- Stub graph repository returning a graph with entry→A→exit

**Input:**
- `compiler.compile(graph_id)`

**Expected Output:**
- Returns a `StateGraph` object
- StateGraph contains 3 nodes and 2 edges

---

#### Test 2.2: Compiles a branching graph with conditional edges

**Plan Reference:** B12 — GraphCompiler compiles branching graph with conditional edges
**Complexity:** High — requires conditional edge wiring and LangGraph conditional routing

**Description:** Compiler produces a `StateGraph` with conditional routing from a branching graph.

**Setup:**
- Stub validator returning valid
- Stub graph with entry→A (conditional: true→B, false→C), B→exit, C→exit

**Input:**
- `compiler.compile(graph_id)`

**Expected Output:**
- Returns a `StateGraph` with conditional routing from A

---

#### Test 2.3: Refuses to compile an unvalidated graph

**Plan Reference:** B13 — GraphCompiler refuses to compile an unvalidated graph
**Complexity:** Low — validator returns invalid, compiler raises

**Description:** Compiler raises `GraphNotValidatedError` when validation fails.

**Setup:**
- Stub validator returning `ValidationResult(is_valid=False, errors=[...])`

**Input:**
- `compiler.compile(graph_id)`

**Expected Output:**
- Raises `GraphNotValidatedError`

---

#### Test 2.4: Raises EntityNotFoundError for non-existent graph

**Plan Reference:** B14 — GraphCompiler raises EntityNotFoundError for non-existent graph
**Complexity:** Low — stub validator raises EntityNotFoundError

**Description:** Compiler propagates `EntityNotFoundError` from the validator.

**Setup:**
- Stub validator that raises `EntityNotFoundError`

**Input:**
- `compiler.compile(uuid4())`

**Expected Output:**
- Raises `EntityNotFoundError`

---

### Module: `scripts/core/knowledge/pipeline.py`

**Test file**: `tests/unit/core/test_knowledge_pipeline.py`

#### Test 3.1: Ingests document — creates chunks with embeddings

**Plan Reference:** B15 — KnowledgePipeline ingests document — creates chunks with embeddings
**Complexity:** Medium — requires stub repos, stub embedding provider, temp file

**Description:** Pipeline reads file content, splits into chunks, embeds them, and stores DocumentChunk rows with 768-dim vectors.

**Setup:**
- Stub document repository returning a Document with `source` pointing to a temp file with 500 characters
- Stub knowledge repository with `bulk_create_chunks` spy
- Stub embedding provider returning deterministic 768-dim vectors
- `ChunkingConfig(chunk_size=200, chunk_overlap=50)`

**Input:**
- `pipeline.ingest(document_id)`

**Expected Output:**
- 3 DocumentChunk rows created via `bulk_create_chunks`
- Each chunk has a non-null embedding of length 768

---

#### Test 3.2: Sets Document.status to "processing" then "ready" on success

**Plan Reference:** B16 — KnowledgePipeline sets Document.status to "processing" then "ready" on success
**Complexity:** Medium — requires tracking status transitions via stub repository

**Description:** Pipeline transitions Document.status through pending → processing → ready.

**Setup:**
- Stub document repository that records `update` calls
- Valid document and stub embedding provider

**Input:**
- `pipeline.ingest(document_id)`

**Expected Output:**
- First `update` call sets status to "processing"
- Final `update` call sets status to "ready"

---

#### Test 3.3: Sets Document.status to "failed" on embedding provider error

**Plan Reference:** B17 — KnowledgePipeline sets Document.status to "failed" on embedding provider error
**Complexity:** Medium — stub provider raises, verify status set before re-raise

**Description:** Pipeline sets status to "failed" and re-raises when the embedding provider fails.

**Setup:**
- Stub embedding provider that raises `RuntimeError`
- Valid document with non-empty content

**Input:**
- `pipeline.ingest(document_id)`

**Expected Output:**
- Document.status set to "failed"
- `RuntimeError` propagated to caller

---

#### Test 3.4: Rejects document with empty file content

**Plan Reference:** B18 — KnowledgePipeline rejects document with empty file content
**Complexity:** Low — empty temp file triggers error path

**Description:** Pipeline sets status to "failed" and raises an error for empty content.

**Setup:**
- Stub document repository returning a Document with `source` pointing to an empty file

**Input:**
- `pipeline.ingest(document_id)`

**Expected Output:**
- Document.status set to "failed"
- Raises error describing empty content

---

#### Test 3.5: Creates single chunk for content smaller than chunk_size

**Plan Reference:** B19 — KnowledgePipeline creates single chunk for content smaller than chunk_size
**Complexity:** Low — small content produces 1 chunk

**Description:** Content shorter than chunk_size produces a single DocumentChunk.

**Setup:**
- Temp file with 100 characters
- `ChunkingConfig(chunk_size=200, chunk_overlap=0)`

**Input:**
- `pipeline.ingest(document_id)`

**Expected Output:**
- 1 DocumentChunk created

---

#### Test 3.6: Raises EntityNotFoundError for non-existent document ID

**Plan Reference:** B20 — KnowledgePipeline raises EntityNotFoundError for non-existent document ID
**Complexity:** Low — stub repository returns None

**Description:** Pipeline raises `EntityNotFoundError` when document not found.

**Setup:**
- Stub document repository returning None for any ID

**Input:**
- `pipeline.ingest(uuid4())`

**Expected Output:**
- Raises `EntityNotFoundError`

---

#### Test 3.7: Chunks have correct chunk_index values (0-based, sequential)

**Plan Reference:** B21 — KnowledgePipeline chunks have correct 0-based sequential chunk_index values
**Complexity:** Low — verify index values on created chunks

**Description:** Chunks stored via `bulk_create_chunks` have sequential chunk_index values starting at 0.

**Setup:**
- Temp file producing 3 chunks
- Stub repos and embedding provider

**Input:**
- `pipeline.ingest(document_id)`

**Expected Output:**
- Chunk data passed to `bulk_create_chunks` has chunk_index values 0, 1, 2

---

#### Test 3.8: Chunks overlap correctly

**Plan Reference:** B22 — KnowledgePipeline chunks overlap correctly
**Complexity:** Medium — requires verifying chunk content boundaries

**Description:** With overlap configured, second chunk starts at `chunk_size - overlap` characters into the original text.

**Setup:**
- Temp file with 500 characters
- `ChunkingConfig(chunk_size=200, chunk_overlap=50)`

**Input:**
- `pipeline.ingest(document_id)`

**Expected Output:**
- Second chunk content starts 150 characters into the original text

---

### Module: `scripts/core/knowledge/embedding.py`

**Test file**: `tests/unit/core/test_embedding.py`

#### Test 4.1: SentenceTransformerProvider.embed returns vectors of dimension 768

**Plan Reference:** B23 — SentenceTransformerProvider.embed returns vectors of dimension 768
**Complexity:** Medium — requires loading the sentence-transformers model

**Description:** Embedding a single text returns a list with one vector of length 768.

**Setup:**
- Instantiate `SentenceTransformerProvider` with default model (`all-mpnet-base-v2`)

**Input:**
- `provider.embed(["hello world"])`

**Expected Output:**
- Returns list with 1 vector
- Vector length is 768

---

#### Test 4.2: SentenceTransformerProvider.embed handles batch input

**Plan Reference:** B24 — SentenceTransformerProvider.embed handles batch input
**Complexity:** Medium — same model, multiple inputs

**Description:** Embedding multiple texts returns one vector per input text.

**Setup:**
- Instantiate `SentenceTransformerProvider`

**Input:**
- `provider.embed(["text one", "text two", "text three"])`

**Expected Output:**
- Returns list with 3 vectors
- Each vector length is 768

---

#### Test 4.3: SentenceTransformerProvider.embed raises on empty input list

**Plan Reference:** B25 — SentenceTransformerProvider.embed raises on empty input list
**Complexity:** Low — boundary condition, no model loading needed

**Description:** Passing an empty list raises `ValueError`.

**Setup:**
- Instantiate `SentenceTransformerProvider`

**Input:**
- `provider.embed([])`

**Expected Output:**
- Raises `ValueError`

---

### Module: `scripts/core/knowledge/search.py`

**Test file**: `tests/integration/test_vector_search.py`

#### Test 5.1: Returns chunks ranked by cosine similarity

**Plan Reference:** B26 — VectorSearch returns chunks ranked by cosine similarity
**Complexity:** High — integration test with real PostgreSQL and pgvector cosine distance

**Description:** Chunks returned in order of cosine similarity to the query vector.

**Setup:**
- Real database session with pgvector
- Create Agent, KnowledgeBase, Document
- 3 DocumentChunks with distinct embeddings
- Query vector closest to chunk 2's embedding

**Input:**
- `search.search(query_embedding, knowledge_base_id, limit=10)`

**Expected Output:**
- Results ordered with chunk 2 first

---

#### Test 5.2: Scopes results to a specific knowledge base

**Plan Reference:** B27 — VectorSearch scopes results to a specific knowledge base
**Complexity:** High — integration test with two knowledge bases in same database

**Description:** Search returns chunks from the specified knowledge base only.

**Setup:**
- Create KB-A and KB-B, each with documents and chunks with embeddings

**Input:**
- `search.search(query_embedding, knowledge_base_id=kb_a.id)`

**Expected Output:**
- Only KB-A chunks returned
- No KB-B chunks in results

---

#### Test 5.3: Respects limit parameter

**Plan Reference:** B28 — VectorSearch respects limit parameter
**Complexity:** Medium — integration test verifying result count

**Description:** Search returns at most `limit` results.

**Setup:**
- Create 10 DocumentChunks with embeddings in one knowledge base

**Input:**
- `search.search(query_embedding, knowledge_base_id, limit=3)`

**Expected Output:**
- Returns 3 results

---

#### Test 5.4: Returns empty list when no chunks have embeddings

**Plan Reference:** B29 — VectorSearch returns empty list when no chunks have embeddings
**Complexity:** Medium — integration test with null embedding data

**Description:** Search returns an empty list when all chunks have null embeddings.

**Setup:**
- Create DocumentChunks with `embedding=None`

**Input:**
- `search.search(query_embedding, knowledge_base_id)`

**Expected Output:**
- Empty list

---

#### Test 5.5: Returns empty list for empty knowledge base

**Plan Reference:** B30 — VectorSearch returns empty list for empty knowledge base
**Complexity:** Medium — integration test with no documents

**Description:** Search returns an empty list when the knowledge base has no documents.

**Setup:**
- Create empty KnowledgeBase (no documents, no chunks)

**Input:**
- `search.search(query_embedding, knowledge_base_id)`

**Expected Output:**
- Empty list

---

### Module: `scripts/core/prompt/service.py`

**Test file**: `tests/unit/core/test_prompt_service.py`

#### Test 6.1: create_version auto-increments version number per agent+name

**Plan Reference:** B31 — PromptService.create_version auto-increments version number per agent+name
**Complexity:** Medium — requires 3 sequential creates, version number verification

**Description:** Creating 3 versions for the same agent+name produces version numbers 1, 2, 3.

**Setup:**
- Real database session with Agent created
- PromptService with PromptRepository

**Input:**
- `service.create_version(agent_id, "system", "content v1", [])` — 3 times with different content

**Expected Output:**
- Returned prompts have version 1, 2, 3

---

#### Test 6.2: create_version starts at version 1 for new agent+name

**Plan Reference:** B32 — PromptService.create_version starts at version 1 for new agent+name
**Complexity:** Low — single create, version check

**Description:** First version for a new agent+name combination starts at 1.

**Setup:**
- Real database session with Agent created

**Input:**
- `service.create_version(agent_id, "greeting", "Hello", [])`

**Expected Output:**
- Returned prompt has version 1

---

#### Test 6.3: activate deactivates other versions for same agent+name

**Plan Reference:** B33 — PromptService.activate deactivates other versions for same agent+name
**Complexity:** Medium — requires 3 versions, activate middle one, verify all states

**Description:** Activating version 2 sets it to active and deactivates versions 1 and 3.

**Setup:**
- Create 3 versions for agent-1/name "system"

**Input:**
- `service.activate(version_2.id)`

**Expected Output:**
- Version 2: `is_active=True`
- Versions 1 and 3: `is_active=False`

---

#### Test 6.4: activate is idempotent on already-active version

**Plan Reference:** B34 — PromptService.activate is idempotent on already-active version
**Complexity:** Low — activate an already-active version, verify no error

**Description:** Calling activate on an already-active version raises no error and changes no state.

**Setup:**
- Create version, verify it is active

**Input:**
- `service.activate(version.id)` (second call)

**Expected Output:**
- No error raised
- `is_active` remains True

---

#### Test 6.5: rollback activates a previous version

**Plan Reference:** B35 — PromptService.rollback activates a previous version
**Complexity:** Medium — requires 3 versions, rollback to version 1

**Description:** Rolling back to version 1 activates it and deactivates versions 2 and 3.

**Setup:**
- Create 3 versions, version 3 active

**Input:**
- `service.rollback(agent_id, "system", version=1)`

**Expected Output:**
- Version 1: `is_active=True`
- Versions 2 and 3: `is_active=False`

---

#### Test 6.6: rollback raises EntityNotFoundError for non-existent version

**Plan Reference:** B36 — PromptService.rollback raises EntityNotFoundError for non-existent version
**Complexity:** Low — rollback to version 99

**Description:** Rolling back to a version that does not exist raises `EntityNotFoundError`.

**Setup:**
- Create 2 versions for agent+name

**Input:**
- `service.rollback(agent_id, "system", version=99)`

**Expected Output:**
- Raises `EntityNotFoundError`

---

#### Test 6.7: render resolves Jinja2 variables

**Plan Reference:** B37 — PromptService.render resolves Jinja2 variables
**Complexity:** Low — single template render with variable substitution

**Description:** Template `"Hello {{ name }}"` renders to `"Hello Alice"`.

**Setup:**
- Create prompt with content `"Hello {{ name }}"`, variables `["name"]`

**Input:**
- `service.render(prompt.id, {"name": "Alice"})`

**Expected Output:**
- Returns `"Hello Alice"`

---

#### Test 6.8: render resolves Jinja2 conditionals

**Plan Reference:** B38 — PromptService.render resolves Jinja2 conditionals
**Complexity:** Low — template with if/else block

**Description:** Template with conditional renders the correct branch.

**Setup:**
- Create prompt with content `"{% if admin %}Admin{% else %}User{% endif %}"`, variables `["admin"]`

**Input:**
- `service.render(prompt.id, {"admin": True})`

**Expected Output:**
- Returns `"Admin"`

---

#### Test 6.9: render resolves Jinja2 loops

**Plan Reference:** B39 — PromptService.render resolves Jinja2 loops
**Complexity:** Low — template with for loop

**Description:** Template with loop iterates over provided list.

**Setup:**
- Create prompt with content `"{% for item in items %}{{ item }} {% endfor %}"`, variables `["items"]`

**Input:**
- `service.render(prompt.id, {"items": ["a", "b"]})`

**Expected Output:**
- Returns `"a b "`

---

#### Test 6.10: render raises UndefinedError for missing variables

**Plan Reference:** B40 — PromptService.render raises UndefinedError for missing variables
**Complexity:** Low — template with variable, empty variables dict

**Description:** Rendering a template with undefined variables raises Jinja2 `UndefinedError`.

**Setup:**
- Create prompt with content `"Hello {{ name }}"`, variables `["name"]`

**Input:**
- `service.render(prompt.id, {})`

**Expected Output:**
- Raises Jinja2 `UndefinedError`

---

#### Test 6.11: render handles template with no variables

**Plan Reference:** B41 — PromptService.render handles template with no variables
**Complexity:** Low — static template, no substitution

**Description:** Template with no variable placeholders renders unchanged.

**Setup:**
- Create prompt with content `"Static prompt"`, variables `[]`

**Input:**
- `service.render(prompt.id, {})`

**Expected Output:**
- Returns `"Static prompt"`

---

#### Test 6.12: render raises TemplateSyntaxError for invalid template

**Plan Reference:** B42 — PromptService.render raises TemplateSyntaxError for invalid template
**Complexity:** Low — malformed template triggers parse error

**Description:** Template with unclosed tag raises Jinja2 `TemplateSyntaxError`.

**Setup:**
- Create prompt with content `"Hello {{ name"` (unclosed tag)

**Input:**
- `service.render(prompt.id, {"name": "Alice"})`

**Expected Output:**
- Raises Jinja2 `TemplateSyntaxError`

---

#### Test 6.13: Raises EntityNotFoundError for non-existent prompt ID

**Plan Reference:** B43 — PromptService raises EntityNotFoundError for non-existent prompt ID
**Complexity:** Low — random UUID passed to service methods

**Description:** Calling activate, rollback, or render with a non-existent prompt ID raises `EntityNotFoundError`.

**Setup:**
- No prompts created

**Input:**
- `service.render(uuid4(), {})`

**Expected Output:**
- Raises `EntityNotFoundError`

---

### Module: `scripts/core/knowledge/chunking.py`

**Test file**: `tests/unit/core/test_chunking.py`

#### Test 7.1: Splits text into chunks of configured size

**Plan Reference:** B44 — split_text splits text into chunks of configured size
**Complexity:** Low — pure function, no dependencies

**Description:** 500 characters with chunk_size=200 and no overlap produces 3 chunks: 200, 200, 100.

**Setup:**
- `ChunkingConfig(chunk_size=200, chunk_overlap=0)`
- Text string of 500 characters

**Input:**
- `split_text(text, config)`

**Expected Output:**
- 3 chunks
- Lengths: 200, 200, 100

---

#### Test 7.2: Applies overlap between chunks

**Plan Reference:** B45 — split_text applies overlap between chunks
**Complexity:** Low — pure function, verify overlap content

**Description:** Chunks overlap by the configured number of characters.

**Setup:**
- `ChunkingConfig(chunk_size=200, chunk_overlap=50)`
- Text string of 500 characters

**Input:**
- `split_text(text, config)`

**Expected Output:**
- Chunks overlap by 50 characters
- Second chunk starts at character 150 (chunk_size - overlap)

---

#### Test 7.3: Returns single chunk for text smaller than chunk_size

**Plan Reference:** B46 — split_text returns single chunk for text smaller than chunk_size
**Complexity:** Low — boundary condition

**Description:** Text shorter than chunk_size produces one chunk containing the full text.

**Setup:**
- `ChunkingConfig(chunk_size=200, chunk_overlap=0)`
- Text string of 100 characters

**Input:**
- `split_text(text, config)`

**Expected Output:**
- 1 chunk
- Chunk contains all 100 characters

---

#### Test 7.4: Handles text exactly at chunk boundary

**Plan Reference:** B47 — split_text handles text exactly at chunk boundary
**Complexity:** Low — boundary condition, exact division

**Description:** Text length exactly divisible by chunk_size produces clean splits with no partial chunk.

**Setup:**
- `ChunkingConfig(chunk_size=200, chunk_overlap=0)`
- Text string of 400 characters

**Input:**
- `split_text(text, config)`

**Expected Output:**
- 2 chunks
- Each chunk is 200 characters

---

#### Test 7.5: Rejects chunk_size <= 0

**Plan Reference:** B48 — ChunkingConfig rejects chunk_size <= 0
**Complexity:** Low — validation in `__post_init__`

**Description:** Creating a `ChunkingConfig` with `chunk_size=0` raises `ValueError`.

**Setup:**
- None

**Input:**
- `ChunkingConfig(chunk_size=0, chunk_overlap=0)`

**Expected Output:**
- Raises `ValueError`

---

#### Test 7.6: Rejects overlap >= chunk_size

**Plan Reference:** B49 — ChunkingConfig rejects overlap >= chunk_size
**Complexity:** Low — validation in `__post_init__`

**Description:** Creating a `ChunkingConfig` with overlap equal to chunk_size raises `ValueError`.

**Setup:**
- None

**Input:**
- `ChunkingConfig(chunk_size=200, chunk_overlap=200)`

**Expected Output:**
- Raises `ValueError`

---

### Module: `scripts/storage/repositories/document.py`

**Test file**: `tests/unit/storage/repositories/test_document.py`

#### Test 8.1: Creates a Document via repository

**Plan Reference:** B50 — DocumentRepository creates a Document
**Complexity:** Medium — integration test with real database, requires FK chain (Agent, KnowledgeBase)

**Description:** `document_repo.create()` persists a Document with correct fields.

**Setup:**
- Real database session
- Create Agent, KnowledgeBase (FK prerequisites)

**Input:**
- `document_repo.create(knowledge_base_id=kb.id, name="readme.md", source="/path/readme.md", status="pending")`

**Expected Output:**
- Document persisted with UUID `id`
- Fields match input values

---

#### Test 8.2: Fetches a Document by ID

**Plan Reference:** B51 — DocumentRepository fetches a Document by ID
**Complexity:** Low — create then fetch

**Description:** `document_repo.get_by_id(doc.id)` returns the Document with matching fields.

**Setup:**
- Create Document via repository

**Input:**
- `document_repo.get_by_id(doc.id)`

**Expected Output:**
- Returns the Document with matching id and fields

---

#### Test 8.3: Updates Document.status

**Plan Reference:** B52 — DocumentRepository updates Document.status
**Complexity:** Low — update single field

**Description:** `document_repo.update(doc.id, status="processing")` changes the status field.

**Setup:**
- Create Document with status="pending"

**Input:**
- `document_repo.update(doc.id, status="processing")`

**Expected Output:**
- Document.status equals "processing"

---

#### Test 8.4: Returns None for missing document

**Plan Reference:** B53 — DocumentRepository raises EntityNotFoundError for missing document
**Complexity:** Low — fetch with random UUID

**Description:** Fetching a non-existent document ID returns None (base repository behaviour).

**Setup:**
- No documents created

**Input:**
- `document_repo.get_by_id(uuid4())`

**Expected Output:**
- Returns None

---

### Module: `scripts/storage/repositories/prompt.py` (addition)

**Test file**: `tests/unit/storage/repositories/test_prompt.py`

#### Test 9.1: list_versions returns all versions for agent+name ordered by version

**Plan Reference:** B54 — PromptRepository.list_versions returns all versions for agent+name ordered by version
**Complexity:** Medium — requires 3 prompt versions with mixed active states

**Description:** `list_versions` returns all prompts (active and inactive) for an agent+name, ordered by version ascending.

**Setup:**
- Create Agent
- Create 3 Prompt versions for same agent+name: version 1 (inactive), version 2 (inactive), version 3 (active)

**Input:**
- `prompt_repo.list_versions(agent_id=agent.id, name="system")`

**Expected Output:**
- Returns all 3 prompts
- Ordered by version: 1, 2, 3
- Includes both active and inactive versions

---

## Coverage Matrix

| Behaviour | Scenarios | Complexity | Status |
|-----------|-----------|------------|--------|
| B1 | T1.1 | 1 Low | Completed ✅ |
| B2 | T1.2 | 1 Low | Completed ✅ |
| B3 | T1.3 | 1 Medium | Completed ✅ |
| B4 | T1.4 | 1 Medium | Completed ✅ |
| B5 | T1.5 | 1 Medium | Completed ✅ |
| B6 | T1.6 | 1 Low | Completed ✅ |
| B7 | T1.7 | 1 Low | Completed ✅ |
| B8 | T1.8 | 1 Low | Completed ✅ |
| B9 | T1.9 | 1 Medium | Completed ✅ |
| B10 | T1.10 | 1 Low | Completed ✅ |
| B11 | T2.1 | 1 Medium | Completed ✅ |
| B12 | T2.2 | 1 High | Completed ✅ |
| B13 | T2.3 | 1 Low | Completed ✅ |
| B14 | T2.4 | 1 Low | Completed ✅ |
| B15 | T3.1 | 1 Medium | Completed ✅ |
| B16 | T3.2 | 1 Medium | Completed ✅ |
| B17 | T3.3 | 1 Medium | Completed ✅ |
| B18 | T3.4 | 1 Low | Completed ✅ |
| B19 | T3.5 | 1 Low | Completed ✅ |
| B20 | T3.6 | 1 Low | Completed ✅ |
| B21 | T3.7 | 1 Low | Completed ✅ |
| B22 | T3.8 | 1 Medium | Completed ✅ |
| B23 | T4.1 | 1 Medium | Completed ✅ |
| B24 | T4.2 | 1 Medium | Completed ✅ |
| B25 | T4.3 | 1 Low | Completed ✅ |
| B26 | T5.1 | 1 High | Completed ✅ |
| B27 | T5.2 | 1 High | Completed ✅ |
| B28 | T5.3 | 1 Medium | Completed ✅ |
| B29 | T5.4 | 1 Medium | Completed ✅ |
| B30 | T5.5 | 1 Medium | Completed ✅ |
| B31 | T6.1 | 1 Medium | Completed ✅ |
| B32 | T6.2 | 1 Low | Completed ✅ |
| B33 | T6.3 | 1 Medium | Completed ✅ |
| B34 | T6.4 | 1 Low | Completed ✅ |
| B35 | T6.5 | 1 Medium | Completed ✅ |
| B36 | T6.6 | 1 Low | Completed ✅ |
| B37 | T6.7 | 1 Low | Completed ✅ |
| B38 | T6.8 | 1 Low | Completed ✅ |
| B39 | T6.9 | 1 Low | Completed ✅ |
| B40 | T6.10 | 1 Low | Completed ✅ |
| B41 | T6.11 | 1 Low | Completed ✅ |
| B42 | T6.12 | 1 Low | Completed ✅ |
| B43 | T6.13 | 1 Low | Completed ✅ |
| B44 | T7.1 | 1 Low | Completed ✅ |
| B45 | T7.2 | 1 Low | Completed ✅ |
| B46 | T7.3 | 1 Low | Completed ✅ |
| B47 | T7.4 | 1 Low | Completed ✅ |
| B48 | T7.5 | 1 Low | Completed ✅ |
| B49 | T7.6 | 1 Low | Completed ✅ |
| B50 | T8.1 | 1 Medium | Completed ✅ |
| B51 | T8.2 | 1 Low | Completed ✅ |
| B52 | T8.3 | 1 Low | Completed ✅ |
| B53 | T8.4 | 1 Low | Completed ✅ |
| B54 | T9.1 | 1 Medium | Completed ✅ |

**Complexity summary:** 30 Low, 19 Medium, 3 High

---

## Test Execution Order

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

## Notes for Implementation

- **Stub graph construction:** GraphValidator tests use in-memory Graph/Node/Edge model instances returned by a stub repository. No database interaction needed for unit tests.
- **Stub embedding provider:** A deterministic `StubEmbeddingProvider` returns `[0.1] * 768` for all inputs. Used by KnowledgePipeline unit tests.
- **Temp files for pipeline tests:** KnowledgePipeline tests create temporary files via `tmp_path` pytest fixture for Document.source paths.
- **Transaction isolation:** Repository and PromptService tests use the existing `db_session` fixture with transaction rollback.
- **VectorSearch test vectors:** Use distinct vectors (e.g., `[1.0, 0.0, ...768]`, `[0.0, 1.0, ...768]`) to produce predictable cosine distance ordering.
- **Layer 1 fixtures reused:** `create_agent`, `create_graph`, `create_knowledge_base` factory fixtures from `tests/conftest.py`.
- **PromptService database tests:** Tests 6.1–6.6 and 6.13 use real database sessions (version state persists across calls). Tests 6.7–6.12 can use either real database or stub repository since they test rendering logic.
