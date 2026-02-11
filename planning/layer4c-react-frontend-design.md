# Layer 4c: React Frontend — Design Document

**Status**: Approved

---

## 1. Problem Statement

### 1.1 Current Situation

Layers 1–4b deliver a complete backend: data persistence, domain services, testing framework, and a REST API with 35+ endpoints. All interaction requires `curl`, Postman, or test clients. There is no visual interface for building agents, designing graphs, managing knowledge, running tests, or chatting with agents.

**Evidence:**

- No `scripts/ui/` directory exists — no frontend code, no build configuration
- All 35+ API endpoints are functional but only consumable via HTTP tools
- Graph design requires manually constructing JSON payloads for nodes, edges, and positions — no visual editor
- Test results are JSON blobs — no dashboard, no comparison visualisation
- Chat sessions require sequential API calls — no conversational interface
- Document ingestion currently reads from file paths on disk (`Path(document.source).read_text()`) — no file upload mechanism

### 1.2 Root Cause

Layers 1–4b were deliberately scoped as API-first. The frontend was deferred to Layer 4c so that the API surface would be stable before building the UI. That API surface is now complete and tested.

---

## 2. Goals & Non-Goals

### 2.1 Goals

**Primary:**

1. Build a polished React SPA that consumes all existing API endpoints
2. Implement a drag-and-drop graph editor using React Flow with node palette, edge drawing, and configuration panels
3. Provide a file upload UI supporting txt, csv, json, docx, and pdf — with backend file parsing and ingestion
4. Build a real-time chat interface for manual agent testing with session management
5. Create a test dashboard for running tests, viewing results, and comparing runs with regression highlighting

**Secondary:**

- Polished visual design using shadcn/ui + Tailwind CSS
- Responsive layout (desktop-first, reasonable on tablets)
- Toast notifications for async feedback (success/error states)
- Skeleton loading states for perceived performance

### 2.2 Explicitly Out of Scope

- Authentication and authorisation
  - **Reason:** Local developer tool, single user
- WebSocket upgrade for chat
  - **Reason:** REST polling is sufficient for local use. Architecture supports future upgrade.
- Frontend tests (unit, integration, e2e)
  - **Reason:** Deferred. Backend is well-tested. Frontend tests added if problems arise.
- Mobile responsiveness
  - **Reason:** Developer tool — desktop-first
- Internationalisation
  - **Reason:** English only
- Real-time test run progress (WebSocket)
  - **Reason:** Polling `GET /api/test-runs/{id}` is sufficient
- Export/import of test sets, agents, or graphs
  - **Reason:** Deferred to Layer 4d or beyond

### 2.3 Acceptance Criteria

**Agent Management:**

- List all agents with name, status, creation date
- Create agent via form (name, description)
- Edit agent name, description, status
- Delete agent with confirmation dialog
- Navigate from agent to its graph, prompts, knowledge, tests, and chat

**Graph Editor:**

- React Flow canvas with zoom, pan, minimap
- Node palette sidebar with draggable node types (entry, exit, entry_exit, custom processing)
- Drag node from palette onto canvas to create via API
- Draw edges between nodes by dragging from source handle to target handle
- Select edge type (unconditional/conditional) and set condition for conditional edges
- Click node to open configuration panel (name, node_type, configuration JSON, prompt_id, knowledge_base_id)
- Node positions persist to backend on drag-end (`position_x`, `position_y`)
- Validate button triggers `POST /api/graphs/{id}/validate` — errors displayed as badges on affected nodes
- Compile button triggers `POST /api/graphs/{id}/compile` — success/failure toast
- Delete nodes and edges with confirmation

**Knowledge Base Management:**

- List knowledge bases per agent
- Create knowledge base (name)
- File upload zone (drag-and-drop + click to browse)
- Supported formats: .txt, .csv, .json, .docx, .pdf
- Upload progress indicator
- Document list with status badges (pending, processing, ready, failed)
- Trigger ingestion button per document
- Status auto-refreshes via polling until ready/failed

**Prompt Management:**

- List prompts per agent (grouped by name, showing versions)
- Create new prompt version (name, content, variables)
- Jinja2 template editor with syntax highlighting
- Activate/rollback version with single click
- Preview render with variable input form
- Active version highlighted in list

**Chat Interface:**

- Create session for selected agent
- Message input with send button (Enter to send)
- Message bubbles (user/assistant) with timestamps
- Conversation history scrolls to bottom on new message
- Loading indicator while waiting for response
- Reset session button (clears history, resets agent state)
- Session persists across page navigation (within same browser session)

**Test Dashboard:**

- Test set list per agent (name, description, case count)
- Create/edit test sets
- Test case builder — multi-turn editor (add/remove turns, set expected responses, select evaluators per turn)
- Test generation form (Jinja2 template input, persona builder)
- Run test button — starts test run, shows progress (polling status)
- Results view — per-case pass/fail, scores per evaluator, expandable transcript
- Run comparison — select two runs, side-by-side score diffs, regression highlighting (red for regressions)

---

## 3. Proposed Solution

### 3.1 Overview

Layer 4c adds a React SPA in `scripts/ui/` built with Vite, TypeScript, and Tailwind CSS. The UI uses shadcn/ui for polished components, React Flow for the graph editor, and TanStack Query for server state management. A thin API client layer mirrors the backend Pydantic schemas as TypeScript interfaces.

Additionally, a backend file upload endpoint is added to `scripts/api/routers/knowledge.py` with file parsers for txt, csv, json, docx, and pdf formats. Files are saved to disk and the existing `KnowledgePipeline` ingestion flow processes them.

### 3.2 Key Design Decisions

#### Decision 1: Component Library — shadcn/ui + Tailwind CSS

**Category:** UI
**Choice:** shadcn/ui components with Tailwind CSS utility classes. Components are copy-pasted into the project (not an npm dependency), giving full control over styling and behaviour.

**Rationale:** Developer tool aesthetic — clean, functional, professional. shadcn/ui provides pre-built components (buttons, dialogs, forms, tables, toasts, tabs) that are accessible and customisable. Tailwind eliminates CSS file management overhead. Tree-shaking is automatic since components are local.

**Rejected:**

- Material UI: heavier bundle, opinionated design language, harder to customise
- Chakra UI: similar to MUI but less adoption
- Headless UI + custom CSS: more work for equivalent polish

#### Decision 2: State Management — TanStack Query + Zustand

**Category:** Architecture
**Choice:** TanStack Query (React Query) for all server state (API data). Zustand for minimal client-only UI state (selected node, sidebar open, modal state).

**Rationale:** TanStack Query handles caching, background refetching, optimistic updates, and loading/error states — which is 90% of what a CRUD-heavy app needs. Zustand is lightweight (2KB) for the remaining UI state. No Redux boilerplate.

**Rejected:**

- Redux Toolkit + RTK Query: too much boilerplate for this scope
- Context API only: no caching, manual refetch logic, scales poorly
- SWR: less featureful than TanStack Query

#### Decision 3: Graph Editor — React Flow with custom node types

**Category:** Feature
**Choice:** React Flow for the graph canvas. Custom node components render differently per `node_type` (entry = green border, exit = red border, entry_exit = blue border, processing = default). A node palette sidebar allows drag-and-drop creation. Edge drawing uses React Flow's built-in handle system.

**Rationale:** React Flow is the standard React library for node-based editors. It handles zoom, pan, minimap, edge routing, and selection. Custom nodes and edges are React components — full styling control.

**Key implementation details:**

- `onNodeDragStop` → `PUT /api/nodes/{id}` with updated `position_x`, `position_y`
- `onConnect` → `POST /api/graphs/{id}/edges` with source/target node IDs
- `onNodesDelete` → `DELETE /api/nodes/{id}`
- `onEdgesDelete` → `DELETE /api/edges/{id}`
- Node palette uses React DnD or React Flow's built-in drag from external source

#### Decision 4: File Upload — Backend multipart endpoint with format parsers

**Category:** Integration
**Choice:** Add `POST /api/knowledge-bases/{kb_id}/documents/upload` accepting `multipart/form-data`. Backend parses file content based on extension using dedicated parsers, saves the raw file to a configurable upload directory, creates the Document record, and optionally auto-triggers ingestion.

**Parsers:**

| Format | Library | Extraction |
|--------|---------|------------|
| .txt | built-in | `file.read().decode('utf-8')` |
| .csv | `csv` (stdlib) | Rows joined as text |
| .json | `json` (stdlib) | Pretty-printed JSON string |
| .docx | `python-docx` | Paragraph text extraction |
| .pdf | `PyPDF2` | Page text extraction |

**Rationale:** The existing `KnowledgePipeline.ingest()` reads from `Path(document.source).read_text()`. By saving uploaded files to disk and setting `document.source` to the file path, the existing pipeline works unchanged. File parsing happens at upload time — the extracted text content is written to a `.txt` file alongside the original, and `source` points to the text file.

**Rejected:**

- Storing file content in the database: PostgreSQL TEXT columns handle this but add complexity to the pipeline
- Parsing at ingestion time: couples format awareness to the pipeline, which should remain format-agnostic
- Client-side parsing: shifts complexity to the frontend, limits format support

#### Decision 5: Routing — React Router v6 with nested routes

**Category:** Architecture
**Choice:** React Router v6 with a layout route structure. Agent detail page contains nested routes for graph, prompts, knowledge, tests, and chat.

**Route structure:**

```
/                           → redirect to /agents
/agents                     → AgentListPage
/agents/:agentId            → AgentDetailLayout (tabs/nav)
/agents/:agentId/graph      → GraphEditorPage
/agents/:agentId/prompts    → PromptManagerPage
/agents/:agentId/knowledge  → KnowledgeManagerPage
/agents/:agentId/tests      → TestDashboardPage
/agents/:agentId/chat       → ChatInterfacePage
```

**Rationale:** Nested routes under `/agents/:agentId/` keep agent context available to all sub-pages. The layout component provides shared navigation (sidebar or tabs). React Router v6 is the standard, supports nested layouts natively.

#### Decision 6: API Client — Typed fetch wrapper

**Category:** Integration
**Choice:** Thin fetch wrapper with TypeScript generics for type-safe API calls. No axios. Response types mirror Pydantic schemas.

**Rationale:** Fetch is built-in, sufficient for REST APIs. A small wrapper adds: base URL configuration, JSON content-type headers, error handling (parse error response body), and TypeScript generics for response typing. TanStack Query wraps these functions for caching.

---

### 3.3 Architecture

**Component Hierarchy:**

```
App
├── Layout (sidebar navigation, header)
│   ├── AgentListPage
│   │   ├── AgentTable (sortable, searchable)
│   │   └── CreateAgentDialog
│   │
│   └── AgentDetailLayout (agent context, sub-navigation tabs)
│       ├── GraphEditorPage
│       │   ├── NodePalette (draggable node types)
│       │   ├── ReactFlowCanvas (nodes, edges, minimap, controls)
│       │   ├── NodeConfigPanel (selected node configuration)
│       │   ├── EdgeConfigDialog (edge type, condition)
│       │   └── ValidationOverlay (error badges on nodes)
│       │
│       ├── PromptManagerPage
│       │   ├── PromptVersionList (grouped by name)
│       │   ├── PromptEditor (Jinja2 content, variables)
│       │   └── PromptPreviewPanel (render with test variables)
│       │
│       ├── KnowledgeManagerPage
│       │   ├── KnowledgeBaseList
│       │   ├── FileUploadZone (drag-and-drop)
│       │   └── DocumentList (status badges, ingest button)
│       │
│       ├── TestDashboardPage
│       │   ├── TestSetList
│       │   ├── TestCaseEditor (multi-turn builder)
│       │   ├── TestGenerationForm (template + personas)
│       │   ├── TestRunPanel (start, status, results)
│       │   └── RunComparisonView (side-by-side diffs)
│       │
│       └── ChatInterfacePage
│           ├── MessageList (user/assistant bubbles)
│           ├── MessageInput (text input + send)
│           └── SessionControls (reset, new session)
```

**Data Flow:**

```
User Action → React Component → TanStack Query Mutation/Query → API Client → FastAPI Backend
                                        ↓
                                  Cache Update → Component Re-render
```

**File Structure:**

```
scripts/ui/
├── index.html
├── package.json
├── tsconfig.json
├── tsconfig.node.json
├── vite.config.ts
├── tailwind.config.ts
├── postcss.config.js
├── components.json              (shadcn/ui config)
├── src/
│   ├── main.tsx                 (React root, QueryClientProvider, RouterProvider)
│   ├── App.tsx                  (route definitions)
│   ├── api/
│   │   ├── client.ts            (base fetch wrapper, error handling)
│   │   ├── agents.ts            (agent CRUD functions)
│   │   ├── graphs.ts            (graph CRUD + validate + compile)
│   │   ├── nodes.ts             (node CRUD)
│   │   ├── edges.ts             (edge CRUD)
│   │   ├── knowledge.ts         (knowledge base CRUD, document upload, ingest)
│   │   ├── prompts.ts           (prompt CRUD, activate, rollback, render)
│   │   ├── chat.ts              (session management, send message, history)
│   │   ├── testing.ts           (test sets, cases, runs, results, comparison)
│   │   └── types.ts             (TypeScript interfaces matching Pydantic schemas)
│   ├── components/
│   │   ├── ui/                  (shadcn/ui components — button, dialog, input, etc.)
│   │   ├── layout/
│   │   │   ├── AppLayout.tsx    (sidebar + main content)
│   │   │   ├── Sidebar.tsx      (main navigation)
│   │   │   └── AgentTabs.tsx    (sub-navigation within agent)
│   │   ├── agents/
│   │   │   ├── AgentTable.tsx
│   │   │   ├── AgentForm.tsx
│   │   │   └── AgentCard.tsx
│   │   ├── graph/
│   │   │   ├── GraphCanvas.tsx  (React Flow wrapper)
│   │   │   ├── NodePalette.tsx
│   │   │   ├── CustomNode.tsx   (React Flow custom node component)
│   │   │   ├── NodeConfigPanel.tsx
│   │   │   └── EdgeConfigDialog.tsx
│   │   ├── knowledge/
│   │   │   ├── FileUploadZone.tsx
│   │   │   └── DocumentList.tsx
│   │   ├── prompts/
│   │   │   ├── PromptEditor.tsx
│   │   │   ├── PromptVersionList.tsx
│   │   │   └── PromptPreview.tsx
│   │   ├── chat/
│   │   │   ├── MessageList.tsx
│   │   │   ├── MessageBubble.tsx
│   │   │   └── MessageInput.tsx
│   │   └── testing/
│   │       ├── TestSetList.tsx
│   │       ├── TestCaseEditor.tsx
│   │       ├── TurnEditor.tsx
│   │       ├── TestRunPanel.tsx
│   │       ├── TestResultView.tsx
│   │       └── RunComparisonView.tsx
│   ├── hooks/
│   │   ├── useAgents.ts         (TanStack Query hooks for agents)
│   │   ├── useGraph.ts          (nodes, edges, validation)
│   │   ├── useKnowledge.ts
│   │   ├── usePrompts.ts
│   │   ├── useChat.ts
│   │   └── useTesting.ts
│   ├── stores/
│   │   └── ui.ts                (Zustand — sidebar state, selected items, modals)
│   ├── pages/
│   │   ├── AgentListPage.tsx
│   │   ├── AgentDetailLayout.tsx
│   │   ├── GraphEditorPage.tsx
│   │   ├── PromptManagerPage.tsx
│   │   ├── KnowledgeManagerPage.tsx
│   │   ├── TestDashboardPage.tsx
│   │   └── ChatInterfacePage.tsx
│   ├── lib/
│   │   └── utils.ts             (cn() helper, formatters)
│   └── styles/
│       └── globals.css          (Tailwind directives, CSS variables for theme)
```

**Backend Additions:**

```
scripts/
├── api/
│   └── routers/
│       └── knowledge.py         (add file upload endpoint)
├── core/
│   └── knowledge/
│       └── file_parser.py       (new — txt, csv, json, docx, pdf parsing)
```

---

### 3.4 Data Model

**New Backend Entities:**

No new database tables. The file upload feature uses the existing `Document` model — `source` stores the path to the saved file on disk.

**New Backend Types:**

```python
# File parser result
@dataclass
class ParsedFile:
    content: str          # Extracted text content
    original_name: str    # Original filename
    file_type: str        # Extension (.txt, .csv, etc.)
```

**TypeScript Interfaces (mirroring Pydantic schemas):**

```typescript
// Core types
interface Agent {
  id: string                // UUID
  name: string
  description: string | null
  status: string
  created_at: string        // ISO 8601
  updated_at: string
}

interface Graph {
  id: string
  name: string
  description: string | null
  agent_id: string
  created_at: string
  updated_at: string
}

interface Node {
  id: string
  graph_id: string
  name: string
  node_type: string         // 'entry' | 'exit' | 'entry_exit' | string
  configuration: Record<string, unknown>
  position_x: number | null
  position_y: number | null
  created_at: string
  updated_at: string
}

interface Edge {
  id: string
  graph_id: string
  source_node_id: string
  target_node_id: string
  edge_type: string         // 'unconditional' | 'conditional'
  condition: string | null
  created_at: string
  updated_at: string
}

// Knowledge types
interface KnowledgeBase {
  id: string
  name: string
  description: string | null
  agent_id: string
  created_at: string
  updated_at: string
}

interface Document {
  id: string
  knowledge_base_id: string
  name: string
  source: string
  status: string            // 'pending' | 'processing' | 'ready' | 'failed'
  created_at: string
  updated_at: string
}

// Prompt types
interface Prompt {
  id: string
  agent_id: string
  name: string
  content: string
  variables: string[]
  version: number
  is_active: boolean
  created_at: string
  updated_at: string
}

// Chat types
interface ChatSession {
  session_id: string
  agent_id: string
  created_at: string
}

interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
}

// Testing types
interface TestSet {
  id: string
  agent_id: string
  name: string
  description: string | null
  created_at: string
  updated_at: string
}

interface TestCase {
  id: string
  test_set_id: string
  name: string
  turns: Turn[]
  created_at: string
  updated_at: string
}

interface Turn {
  user: string
  expected: string
  evaluators: string[]
}

interface TestRun {
  id: string
  test_set_id: string
  agent_id: string
  status: 'pending' | 'running' | 'completed' | 'failed'
  started_at: string | null
  completed_at: string | null
  created_at: string
  updated_at: string
}

interface TestResult {
  id: string
  test_run_id: string
  test_case_id: string
  status: 'passed' | 'failed' | 'error'
  scores: Record<string, number>
  transcript: TranscriptEntry[]
  created_at: string
  updated_at: string
}

interface TranscriptEntry {
  role: 'user' | 'assistant'
  content: string
  expected?: string
}

// Validation types
interface ValidationResult {
  is_valid: boolean
  errors: ValidationError[]
}

interface ValidationError {
  error_type: string
  message: string
  node_ids: string[]
}

// Run comparison types
interface ComparisonResult {
  baseline_run_id: string
  current_run_id: string
  cases: CaseComparison[]
  total_regressions: number
}

interface CaseComparison {
  test_case_id: string
  score_diffs: Record<string, number>
  regressions: string[]
}

// List response wrapper
interface ListResponse<T> {
  items: T[]
  total: number
}
```

---

### 3.5 User Experience

**User Journey — Build and Test an Agent:**

1. **Agent list** — user sees all agents, clicks "New Agent", fills in name/description
2. **Graph editor** — user drags an entry node from the palette, adds processing nodes, draws edges, configures node prompts
3. **Prompts** — user writes a Jinja2 prompt template, sets variables, activates the version
4. **Knowledge** — user drags PDF/DOCX files into upload zone, waits for ingestion to complete
5. **Validate & compile** — user clicks Validate, fixes any errors (highlighted on nodes), clicks Compile
6. **Chat** — user opens chat tab, types a message, sees agent response in real-time
7. **Tests** — user creates a test set, adds multi-turn test cases with expected responses, selects evaluators, runs tests
8. **Results** — user sees pass/fail per case, expands to see transcript and scores
9. **Compare** — user selects a previous run, sees side-by-side score diffs, regressions highlighted in red

**Visual Design Principles:**

- Dark mode by default (developer tool aesthetic) with light mode toggle
- Monospace font for code/template editors (prompt content, JSON configuration)
- Consistent colour coding:
  - Entry nodes: green
  - Exit nodes: red
  - Entry/exit nodes: blue
  - Processing nodes: neutral/grey
  - Passed tests: green
  - Failed tests: red
  - Regressions: red with warning icon
  - Improvements: green with check icon
- Toast notifications for: creation success, validation errors, compilation status, ingestion progress
- Skeleton loading states for all data-fetching views
- Confirmation dialogs for all destructive actions (delete agent, delete node, reset chat)

---

### 3.6 Error Handling & Edge Cases

**API Error Handling:**

| Error | HTTP Status | Frontend Behaviour |
|-------|-------------|-------------------|
| Entity not found | 404 | Toast error + redirect to list page |
| Duplicate name | 409 | Inline form validation message |
| Validation error | 422 | Inline form validation / graph error overlay |
| Graph not validated | 422 | Toast warning "Validate graph before compiling" |
| LLM provider error | 502 | Chat error message bubble "Agent failed to respond" |
| Network error | — | Toast error "Unable to connect to server" |
| Server error | 500 | Toast error with detail message |

**Edge Cases:**

- Agent with no graph
  - **Handling:** Graph editor shows empty canvas with "Create a graph to get started" prompt. Chat/execute disabled with tooltip.
- Graph with no nodes
  - **Handling:** Canvas shows "Drag nodes from the palette to start building". Validate button shows appropriate error.
- File upload with unsupported format
  - **Handling:** Frontend validation rejects before upload. Accepted extensions: .txt, .csv, .json, .docx, .pdf
- Large file upload
  - **Handling:** 10MB limit enforced on backend. Frontend shows file size before upload. Progress indicator during upload.
- Chat session lost (server restart)
  - **Handling:** "Session expired" message, auto-create new session on next message send.
- Test run takes too long
  - **Handling:** Polling continues. Cancel button not available (synchronous backend execution). User sees loading state.
- Empty test set (no cases)
  - **Handling:** Run button disabled with tooltip "Add test cases before running".
- Concurrent graph edits (browser tabs)
  - **Handling:** Not handled — single-user local tool. TanStack Query stale-while-revalidate prevents most issues.

---

### 3.7 Security & Privacy

**Frontend Security:**

- No authentication required (local tool)
- No sensitive data stored in localStorage/sessionStorage beyond UI preferences
- API calls are same-origin (Vite proxy in dev, same server in production)
- File upload restricted to accepted extensions and 10MB max size
- No user-generated HTML rendered unescaped (React's default JSX escaping is sufficient)

**Backend File Upload Security:**

- File extension validation (whitelist: .txt, .csv, .json, .docx, .pdf)
- File size limit (10MB configurable)
- Files saved with UUID filenames (prevent path traversal)
- Upload directory configurable via environment variable (`UPLOAD_DIR`, default `./uploads/`)
- No executable file types accepted

---

### 3.8 Performance Mitigations

**Frontend:**

- TanStack Query caching: stale time 30s, background refetch on window focus
- React Flow `nodesDraggable` debounced position updates (save on drag-end, not during drag)
- Pagination for lists (agents, test sets, test cases, test results) — 20 items per page
- Lazy route loading via React.lazy + Suspense (code-split per page)
- Vite production build with tree-shaking and minification

**Backend File Upload:**

- Streaming file read (FastAPI `UploadFile` uses SpooledTemporaryFile — buffers to disk for large files)
- File parsing is synchronous but fast — largest reasonable document is a few MB of text

**Explicitly Not Optimising:**

- Server-side rendering — not needed for local tool
- Service worker / offline support — always-connected local tool
- Image optimisation — minimal images in dev tool UI
- Virtual scrolling for lists — pagination is sufficient

---

## 4. Dependencies & Constraints

### 4.1 Frontend Dependencies

| Package | Purpose | Version |
|---------|---------|---------|
| react | UI library | ^18 |
| react-dom | React DOM rendering | ^18 |
| react-router-dom | Client-side routing | ^6 |
| @tanstack/react-query | Server state management | ^5 |
| zustand | Client UI state | ^4 |
| @xyflow/react | Graph editor (React Flow v12) | ^12 |
| tailwindcss | Utility CSS | ^3 |
| @radix-ui/* | Headless UI primitives (via shadcn/ui) | latest |
| lucide-react | Icons | latest |
| class-variance-authority | Component variants (shadcn/ui) | latest |
| clsx + tailwind-merge | Class name utilities | latest |
| typescript | Type safety | ^5 |
| vite | Build tool + dev server | ^5 |
| @vitejs/plugin-react | Vite React plugin | latest |

### 4.2 Backend Dependencies (New)

| Package | Purpose |
|---------|---------|
| python-docx | DOCX text extraction |
| PyPDF2 | PDF text extraction |
| python-multipart | FastAPI file upload support |

### 4.3 Technical Constraints

- Vite dev server proxies `/api/*` to FastAPI backend (avoids CORS)
- Production build outputs to `scripts/ui/dist/` — FastAPI can optionally serve static files from there
- TypeScript strict mode enabled
- All API calls go through the typed client layer — no direct fetch calls in components
- shadcn/ui components installed via CLI into `src/components/ui/` — they are project-owned, not external deps
- Files <= 500 lines (applies to frontend code too per project conventions)
- UK English throughout (UI copy, comments, variable names)

### 4.4 Compatibility Requirements

- All 35+ existing API endpoints consumed unchanged
- File upload is the only new backend endpoint
- Existing `KnowledgePipeline.ingest()` works unchanged — file upload saves to disk, sets `document.source`
- React Flow node positions map directly to `Node.position_x` and `Node.position_y` fields

---

## 5. Module Breakdown

### Module 1: Frontend Scaffold

Vite project setup, Tailwind, shadcn/ui, routing, API client, layout shell.

**New files:**
- `scripts/ui/` — entire frontend project directory
- Build configuration (vite.config.ts, tsconfig.json, tailwind.config.ts, package.json)
- `src/main.tsx`, `src/App.tsx` — React root and route definitions
- `src/api/client.ts` — base fetch wrapper
- `src/api/types.ts` — TypeScript interfaces
- `src/components/layout/` — AppLayout, Sidebar
- `src/styles/globals.css` — Tailwind directives

### Module 2: Agent Management UI

Agent list, create, edit, delete. Entry point to the app.

**New files:**
- `src/pages/AgentListPage.tsx`
- `src/pages/AgentDetailLayout.tsx`
- `src/components/agents/AgentTable.tsx`
- `src/components/agents/AgentForm.tsx`
- `src/hooks/useAgents.ts`
- `src/api/agents.ts`

### Module 3: Graph Editor

React Flow canvas, node palette, edge drawing, configuration panel, validation overlay.

**New files:**
- `src/pages/GraphEditorPage.tsx`
- `src/components/graph/GraphCanvas.tsx`
- `src/components/graph/NodePalette.tsx`
- `src/components/graph/CustomNode.tsx`
- `src/components/graph/NodeConfigPanel.tsx`
- `src/components/graph/EdgeConfigDialog.tsx`
- `src/hooks/useGraph.ts`
- `src/api/graphs.ts`, `src/api/nodes.ts`, `src/api/edges.ts`

### Module 4: Knowledge Base + File Upload

Knowledge base management, file upload zone, document list with status, ingestion trigger.

**New files (frontend):**
- `src/pages/KnowledgeManagerPage.tsx`
- `src/components/knowledge/FileUploadZone.tsx`
- `src/components/knowledge/DocumentList.tsx`
- `src/hooks/useKnowledge.ts`
- `src/api/knowledge.ts`

**New/modified files (backend):**
- `scripts/core/knowledge/file_parser.py` — new file with parsers for txt, csv, json, docx, pdf
- `scripts/api/routers/knowledge.py` — add file upload endpoint
- `scripts/api/schemas/knowledge.py` — add upload response schema

### Module 5: Prompt Manager

Prompt version list, editor, activate/rollback, preview render.

**New files:**
- `src/pages/PromptManagerPage.tsx`
- `src/components/prompts/PromptEditor.tsx`
- `src/components/prompts/PromptVersionList.tsx`
- `src/components/prompts/PromptPreview.tsx`
- `src/hooks/usePrompts.ts`
- `src/api/prompts.ts`

### Module 6: Chat Interface

Chat session management, message list, input, session controls.

**New files:**
- `src/pages/ChatInterfacePage.tsx`
- `src/components/chat/MessageList.tsx`
- `src/components/chat/MessageBubble.tsx`
- `src/components/chat/MessageInput.tsx`
- `src/hooks/useChat.ts`
- `src/api/chat.ts`

### Module 7: Test Dashboard

Test set/case management, generation, runs, results, comparison.

**New files:**
- `src/pages/TestDashboardPage.tsx`
- `src/components/testing/TestSetList.tsx`
- `src/components/testing/TestCaseEditor.tsx`
- `src/components/testing/TurnEditor.tsx`
- `src/components/testing/TestGenerationForm.tsx`
- `src/components/testing/TestRunPanel.tsx`
- `src/components/testing/TestResultView.tsx`
- `src/components/testing/RunComparisonView.tsx`
- `src/hooks/useTesting.ts`
- `src/api/testing.ts`

---

## 6. Implementation Order

1. **Module 1: Frontend Scaffold** — project setup, routing, layout, API client
2. **Module 2: Agent Management** — first CRUD UI, validates full stack integration
3. **Module 3: Graph Editor** — most complex UI component, core product value
4. **Module 5: Prompt Manager** — needed to configure graph nodes
5. **Module 4: Knowledge Base + File Upload** — backend parsing + frontend upload
6. **Module 6: Chat Interface** — manual testing requires graph + prompts working
7. **Module 7: Test Dashboard** — final module, depends on all others

---

## 7. Open Questions

All resolved during brainstorming.

- **Q1:** Component library? → shadcn/ui + Tailwind (polished, customisable)
- **Q2:** State management? → TanStack Query + Zustand (server state + UI state)
- **Q3:** File upload formats? → txt, csv, json, docx, pdf (backend parsing in Layer 4c)
- **Q4:** Graph editor depth? → Full drag-and-drop with node palette (React Flow)
- **Q5:** Frontend tests? → Deferred. Add later if problems arise.
- **Q6:** Visual polish level? → Polished. Dark mode default, clean design, loading states, toasts.

---

## 8. References

**Related Documents:**

- Layer 4b brainstorm: `planning/layer4b-testing-api-chat-brainstorm.md`
- Layer 4a design: `planning/layer4a-api-execution-design.md`
- Project overview: `CLAUDE.md`

**External Resources:**

- React Flow documentation — node types, edge handling, custom components
- shadcn/ui documentation — component installation, theming
- TanStack Query documentation — queries, mutations, caching
- Vite documentation — project setup, proxy configuration
- Tailwind CSS documentation — utility classes, dark mode

---

## Approval

**Design Review:**

- [ ] Technical feasibility verified
- [ ] Component architecture sound
- [ ] API integration complete (all endpoints covered)
- [ ] Backend file upload approach appropriate
- [ ] Performance mitigations reasonable
- [ ] Implementation order logical
- [ ] Dependencies identified
- [ ] Open questions resolved

**Approved by:** _Pending_
**Next step:** Create planning document
