# Layer 4c: React Frontend — Planning Document

**Design doc**: `/planning/layer4c-react-frontend-design.md`
**Status**: Approved

---

## Progress

- Phase 0: Design approved, plan under review

---

## 1. Objective

See layer4c-react-frontend-design.md Section 1 (Problem Statement) and Section 2.1 (Goals).

Summary: Build a polished React SPA consuming all 35+ backend API endpoints. Includes a drag-and-drop graph editor (React Flow), file upload with backend parsing (txt, csv, json, docx, pdf), real-time chat interface, and test dashboard with run comparison. Additionally, add a backend file upload endpoint with format parsers.

---

## 2. Scope

See layer4c-react-frontend-design.md Section 2 (Goals & Non-Goals) for complete scope definition.

In Scope Summary:
- Vite + TypeScript + Tailwind + shadcn/ui project scaffold
- Typed API client layer mirroring all Pydantic schemas
- Agent management UI (list, create, edit, delete)
- Graph editor with React Flow (node palette, edge drawing, config panel, validation, compile)
- Knowledge base management with file upload (drag-and-drop, status tracking)
- Backend file upload endpoint + parsers (txt, csv, json, docx, pdf)
- Prompt management (version list, editor, activate, rollback, preview render)
- Chat interface (session management, message bubbles, reset)
- Test dashboard (test sets, cases, runs, results, comparison)
- Dark mode default, polished design, loading states, toasts, confirmations

Out of Scope Summary:
- Frontend tests (deferred)
- Authentication (local tool)
- WebSocket upgrade for chat (REST sufficient)
- Mobile responsiveness (desktop-first)
- Internationalisation
- Real-time test run progress via WebSocket
- Export/import features

---

## 3. Test Strategy Overview

### Frontend

No frontend tests in Layer 4c per user decision. Manual testing via browser during development. Tests added in a future layer if problems arise.

### Backend File Upload + Parsing

Backend additions follow the existing TDD pattern. Tests use FastAPI `TestClient` with stubs.

#### Module B1: File Parser (`scripts/core/knowledge/file_parser.py`)

**Unit tests (no external dependencies beyond libraries):**

Test B1.1: parse_txt extracts text content from .txt file
- Setup: BytesIO with UTF-8 text content
- Expected: Returns content string

Test B1.2: parse_csv extracts rows as text from .csv file
- Setup: BytesIO with CSV content (headers + rows)
- Expected: Returns formatted text with all rows

Test B1.3: parse_json extracts pretty-printed content from .json file
- Setup: BytesIO with JSON object
- Expected: Returns pretty-printed JSON string

Test B1.4: parse_docx extracts paragraph text from .docx file
- Setup: Create in-memory .docx with python-docx, write to BytesIO
- Expected: Returns concatenated paragraph text

Test B1.5: parse_pdf extracts page text from .pdf file
- Setup: Create simple PDF with reportlab or use fixture file, write to BytesIO
- Expected: Returns concatenated page text

Test B1.6: parse_file dispatches to correct parser based on extension
- Setup: Call with filename="doc.txt" and text content
- Expected: Returns text content (dispatched to parse_txt)

Test B1.7: parse_file raises ValueError for unsupported extension
- Setup: Call with filename="doc.exe"
- Expected: Raises ValueError("Unsupported file type: .exe")

Test B1.8: parse_file raises ValueError for empty file content
- Setup: Call with filename="doc.txt" and empty bytes
- Expected: Raises ValueError("File is empty")

#### Module B2: File Upload Endpoint (`scripts/api/routers/knowledge.py`)

**Unit tests (TestClient with stub repos, stub pipeline):**

Test B2.1: POST /api/knowledge-bases/{kb_id}/documents/upload accepts file and returns 201
- Setup: Upload a .txt file via multipart form
- Expected: 201 with DocumentResponse (name=original filename, status="pending")

Test B2.2: Upload endpoint creates document record with saved file path as source
- Setup: Upload .txt file, check stub repo create call
- Expected: repo.create called with source pointing to upload directory

Test B2.3: Upload endpoint rejects unsupported file type with 422
- Setup: Upload a .exe file
- Expected: 422 with error message

Test B2.4: Upload endpoint rejects file exceeding size limit with 422
- Setup: Upload file > 10MB
- Expected: 422 with "File too large" error

Test B2.5: Upload endpoint rejects empty file with 422
- Setup: Upload 0-byte file
- Expected: 422 with "File is empty" error

Test B2.6: Upload endpoint auto-triggers ingestion when auto_ingest=true
- Setup: Upload .txt file with query param `?auto_ingest=true`
- Expected: 201, pipeline.ingest called with document_id

Test B2.7: Upload endpoint saves parsed text content to disk
- Setup: Upload .txt file, check file exists at source path
- Expected: File on disk contains parsed text content

---

## 4. Implementation Approach

### 4.0 Decision References

| Decision | Category | Choice | Constraint | Reversibility |
| -------- | -------- | ------ | ---------- | ------------- |
| Component library | UI | shadcn/ui + Tailwind CSS | Components copied into project | Simple rollback |
| State management | Architecture | TanStack Query + Zustand | Server state via Query, UI state via Zustand | Simple rollback |
| Graph editor | Feature | React Flow v12 with custom nodes | Node positions map to `position_x`/`position_y` | Moderate |
| File upload | Integration | Backend multipart + parsers | txt, csv, json, docx, pdf only | Simple rollback |
| Routing | Architecture | React Router v6 nested routes | Agent context via nested layout | Simple rollback |
| API client | Integration | Typed fetch wrapper | No axios, types mirror Pydantic | Simple rollback |

> Extracted from design document Section 3.2 Decision Cards.

### Module 1: Frontend Scaffold

**What:** Vite project setup, TypeScript, Tailwind CSS, shadcn/ui, React Router, TanStack Query, Zustand, base layout.

**New files:**
```
scripts/ui/
├── index.html
├── package.json
├── tsconfig.json
├── tsconfig.node.json
├── vite.config.ts
├── tailwind.config.ts
├── postcss.config.js
├── components.json
├── src/
│   ├── main.tsx
│   ├── App.tsx
│   ├── api/
│   │   ├── client.ts
│   │   └── types.ts
│   ├── components/
│   │   ├── ui/                    (shadcn components: button, input, dialog, toast, etc.)
│   │   └── layout/
│   │       ├── AppLayout.tsx
│   │       └── Sidebar.tsx
│   ├── stores/
│   │   └── ui.ts
│   ├── lib/
│   │   └── utils.ts
│   └── styles/
│       └── globals.css
```

**Implementation details:**

- `vite.config.ts`: proxy `/api` to `http://localhost:8000` for dev
- `package.json`: React 18, React Router 6, TanStack Query 5, Zustand 4, @xyflow/react 12, Tailwind 3, lucide-react, class-variance-authority, clsx, tailwind-merge
- `client.ts`: base fetch wrapper with generics — `async function apiGet<T>(path: string): Promise<T>`, `apiPost<T, B>`, `apiPut<T, B>`, `apiDelete<T>`, centralised error handling (parse JSON error body, throw typed error)
- `types.ts`: all TypeScript interfaces from design doc Section 3.4
- `AppLayout.tsx`: sidebar (agent navigation, app title) + main content area
- `Sidebar.tsx`: app logo/title, agent list link, active agent sub-navigation (graph, prompts, knowledge, tests, chat)
- `globals.css`: Tailwind directives, CSS variables for dark/light theme
- `ui.ts` (Zustand): `{ sidebarOpen, selectedNodeId, activeModal }` with setters
- Dark mode default via Tailwind `darkMode: 'class'` + document class toggle

### Module 2: Agent Management UI

**What:** Agent list page, create/edit/delete dialogs, agent detail layout with tabbed sub-navigation.

**New files:**
```
src/
├── api/
│   └── agents.ts
├── hooks/
│   └── useAgents.ts
├── components/
│   └── agents/
│       ├── AgentTable.tsx
│       ├── AgentForm.tsx
│       └── AgentStatusBadge.tsx
├── pages/
│   ├── AgentListPage.tsx
│   └── AgentDetailLayout.tsx
```

**Implementation details:**

- `agents.ts`: `createAgent(body)`, `listAgents(params?)`, `getAgent(id)`, `updateAgent(id, body)`, `deleteAgent(id)` — typed fetch calls
- `useAgents.ts`: TanStack Query hooks — `useAgents()` (list), `useAgent(id)` (detail), `useCreateAgent()`, `useUpdateAgent()`, `useDeleteAgent()` mutations with cache invalidation
- `AgentListPage.tsx`: data table with columns [Name, Status, Created, Actions]. "New Agent" button opens dialog. Row click navigates to `/agents/:id/graph`.
- `AgentDetailLayout.tsx`: fetches agent by ID from route param. Shows agent name as page title. Tab navigation: Graph | Prompts | Knowledge | Tests | Chat. `<Outlet />` renders sub-page.
- `AgentTable.tsx`: shadcn Table component. Columns: name (link), status (badge), created_at (formatted date), actions (edit, delete icons).
- `AgentForm.tsx`: reusable form for create/edit. Fields: name (required), description (optional). shadcn Input + Textarea. Form validation inline.
- `AgentStatusBadge.tsx`: coloured badge based on status string.

### Module 3: Graph Editor

**What:** React Flow canvas, node palette with drag-to-create, edge drawing, node config panel, validation overlay, compile button.

**New files:**
```
src/
├── api/
│   ├── graphs.ts
│   ├── nodes.ts
│   └── edges.ts
├── hooks/
│   └── useGraph.ts
├── components/
│   └── graph/
│       ├── GraphCanvas.tsx
│       ├── NodePalette.tsx
│       ├── CustomNode.tsx
│       ├── NodeConfigPanel.tsx
│       └── EdgeConfigDialog.tsx
├── pages/
│   └── GraphEditorPage.tsx
```

**Implementation details:**

- `graphs.ts`: `createGraph(body)`, `getGraph(id)`, `validateGraph(id)`, `compileGraph(id)`
- `nodes.ts`: `createNode(graphId, body)`, `listNodes(graphId)`, `updateNode(id, body)`, `deleteNode(id)`
- `edges.ts`: `createEdge(graphId, body)`, `listEdges(graphId)`, `deleteEdge(id)`
- `useGraph.ts`: TanStack hooks for graph, nodes, edges. Mutations for CRUD with cache invalidation. `useValidateGraph()`, `useCompileGraph()` mutations.

- `GraphEditorPage.tsx`:
  - Fetches or creates graph for current agent
  - Layout: left sidebar (NodePalette) | centre (GraphCanvas) | right sidebar (NodeConfigPanel, shown when node selected)
  - Toolbar: Validate button, Compile button, zoom controls
  - Validation errors stored in local state, passed to canvas for node overlay

- `GraphCanvas.tsx`:
  - Wraps `<ReactFlow>` with custom node types registered
  - Converts backend Node[] to React Flow nodes (id, type, position, data)
  - Converts backend Edge[] to React Flow edges (id, source, target, type, data)
  - Event handlers:
    - `onNodeDragStop` → `updateNode(id, { position_x, position_y })` (debounced save)
    - `onConnect` → `createEdge(graphId, { source_node_id, target_node_id, edge_type: 'unconditional' })`
    - `onNodesDelete` → `deleteNode(id)` for each
    - `onEdgesDelete` → `deleteEdge(id)` for each
    - `onNodeClick` → set `selectedNodeId` in Zustand store
  - Drop handler: receives node type from palette drag, calls `createNode(graphId, { name, node_type, position_x, position_y })`
  - MiniMap, Controls, Background components from React Flow

- `NodePalette.tsx`:
  - Draggable items: Entry, Exit, Entry/Exit, Processing (custom name)
  - Uses HTML5 drag (`draggable`, `onDragStart` sets data transfer with node_type)
  - Colour-coded icons: green (entry), red (exit), blue (entry_exit), grey (processing)

- `CustomNode.tsx`:
  - React Flow custom node component
  - Renders: node name, node_type badge, connection handles (source bottom, target top)
  - Border colour by type: green/red/blue/grey
  - Validation error badge (red dot with count) when errors reference this node
  - Selected state: highlight border

- `NodeConfigPanel.tsx`:
  - Shown when a node is selected (right sidebar)
  - Fields: name (text input), node_type (dropdown), configuration (JSON editor textarea)
  - Prompt selector: dropdown of agent's prompts → sets `configuration.prompt_id`
  - Knowledge base selector: dropdown of agent's KBs → sets `configuration.knowledge_base_id`
  - Save button → `updateNode(id, body)` mutation
  - Delete button → `deleteNode(id)` with confirmation

- `EdgeConfigDialog.tsx`:
  - Opens when user clicks an edge
  - Fields: edge_type (unconditional/conditional radio), condition (text input, shown only for conditional)
  - Currently edges are created as unconditional on connect — this dialog allows editing type + condition

### Module 4: Knowledge Base + File Upload

**What:** Knowledge base list, file upload drop zone, document list with status, backend file upload endpoint + parsers.

**New frontend files:**
```
src/
├── api/
│   └── knowledge.ts
├── hooks/
│   └── useKnowledge.ts
├── components/
│   └── knowledge/
│       ├── KnowledgeBaseList.tsx
│       ├── FileUploadZone.tsx
│       └── DocumentList.tsx
├── pages/
│   └── KnowledgeManagerPage.tsx
```

**New backend files:**
```
scripts/
├── core/
│   └── knowledge/
│       └── file_parser.py
tests/
├── unit/
│   └── core/
│       └── test_file_parser.py
│   └── api/
│       └── test_knowledge_upload.py
```

**Frontend implementation details:**

- `knowledge.ts`: `createKnowledgeBase(body)`, `getKnowledgeBase(id)`, `uploadDocument(kbId, file, autoIngest?)`, `listDocuments(kbId)`, `ingestDocument(docId)`
  - `uploadDocument` uses FormData + fetch with no Content-Type header (browser sets multipart boundary)
- `useKnowledge.ts`: TanStack hooks. `useDocuments(kbId)` with 3s refetch interval when any document has status "pending" or "processing" (auto-stops when all ready/failed).
- `KnowledgeManagerPage.tsx`: list of KBs for agent, create KB dialog, select KB to see documents.
- `KnowledgeBaseList.tsx`: simple list with name, document count, create button.
- `FileUploadZone.tsx`:
  - Drag-and-drop zone with visual feedback (border highlight on drag over)
  - Click to open file browser
  - Accepted extensions: .txt, .csv, .json, .docx, .pdf
  - File validation: max 10MB, extension check before upload
  - Upload progress (indeterminate spinner — fetch doesn't provide upload progress easily)
  - On upload success: invalidate documents query, show toast
  - On upload error: show toast with error message
- `DocumentList.tsx`:
  - Table: name, status (badge), created_at, actions
  - Status badges: pending (yellow), processing (blue spinner), ready (green), failed (red)
  - "Ingest" button for pending documents (when auto_ingest not used)
  - No delete (documents are soft-deleted only via direct API)

**Backend implementation details:**

- `file_parser.py`:
  - `parse_file(filename: str, content: bytes) -> str` — dispatch based on extension
  - `parse_txt(content: bytes) -> str` — decode UTF-8
  - `parse_csv(content: bytes) -> str` — csv.reader, join rows with newlines
  - `parse_json(content: bytes) -> str` — json.loads, json.dumps(indent=2)
  - `parse_docx(content: bytes) -> str` — python-docx, extract paragraph text
  - `parse_pdf(content: bytes) -> str` — PyPDF2, extract page text
  - Raises `ValueError` for unsupported types or empty files

- `knowledge.py` (modified router — new endpoint):
  - `POST /api/knowledge-bases/{kb_id}/documents/upload`
  - Accepts `UploadFile` (FastAPI multipart)
  - Query param: `auto_ingest: bool = False`
  - Validates: file extension whitelist, file size <= 10MB, non-empty
  - Calls `parse_file(filename, content)` to extract text
  - Saves parsed text to `{UPLOAD_DIR}/{uuid}.txt`
  - Creates Document record: `name=original_filename, source=saved_path, knowledge_base_id=kb_id`
  - If `auto_ingest=true`: calls `pipeline.ingest(document_id)`
  - Returns 201 with DocumentResponse

- `pyproject.toml` additions: `python-docx`, `PyPDF2`, `python-multipart`

### Module 5: Prompt Manager

**What:** Prompt version list, Jinja2 editor, activate/rollback, variable preview.

**New files:**
```
src/
├── api/
│   └── prompts.ts
├── hooks/
│   └── usePrompts.ts
├── components/
│   └── prompts/
│       ├── PromptVersionList.tsx
│       ├── PromptEditor.tsx
│       └── PromptPreview.tsx
├── pages/
│   └── PromptManagerPage.tsx
```

**Implementation details:**

- `prompts.ts`: `createPrompt(body)`, `getPrompt(id)`, `activatePrompt(id)`, `rollbackPrompt(body)`, `renderPrompt(id, variables)`
- `usePrompts.ts`: TanStack hooks for prompt operations. `useAgentPrompts(agentId)` fetches prompts for an agent (requires listing — may need a list endpoint or fetch via agent relationship).

  **Note:** The current API has no `GET /api/prompts?agent_id=...` list endpoint. Options:
  - Add a list endpoint in this layer (small backend addition)
  - Fetch via agent detail that includes prompts relationship

  **Decision:** Add `GET /api/prompts?agent_id=...` endpoint — minimal backend change, follows existing pattern.

- `PromptManagerPage.tsx`: left panel (version list grouped by name), right panel (editor or preview). Create button opens editor for new prompt.
- `PromptVersionList.tsx`: grouped by prompt name. Each group shows versions with: version number, is_active badge, created_at. Click to select. Active version highlighted green.
- `PromptEditor.tsx`:
  - Name field (readonly for existing, editable for new)
  - Content textarea with monospace font (Jinja2 template)
  - Variables list (editable tags/chips — add/remove variable names)
  - Save button → `createPrompt()` (creates new version)
  - Activate button → `activatePrompt(id)`
  - Rollback button → select version from dropdown → `rollbackPrompt()`
- `PromptPreview.tsx`:
  - Variable input form: one field per variable declared in prompt
  - "Render" button → `renderPrompt(id, variables)`
  - Rendered output display area

### Module 6: Chat Interface

**What:** Session management, message list, input field, reset.

**New files:**
```
src/
├── api/
│   └── chat.ts
├── hooks/
│   └── useChat.ts
├── components/
│   └── chat/
│       ├── MessageList.tsx
│       ├── MessageBubble.tsx
│       └── MessageInput.tsx
├── pages/
│   └── ChatInterfacePage.tsx
```

**Implementation details:**

- `chat.ts`: `createSession(agentId)`, `sendMessage(sessionId, message)`, `getHistory(sessionId)`, `deleteSession(sessionId)`, `resetSession(sessionId)`
- `useChat.ts`:
  - `useCreateSession()` mutation
  - `useSendMessage()` mutation — optimistic update: immediately append user message to local state, then append assistant response on success
  - `useChatHistory(sessionId)` query — fetches on mount and after send
  - Session ID stored in Zustand (persists across tab changes within agent)

- `ChatInterfacePage.tsx`:
  - On mount: check for existing session in store, or create new
  - Layout: message list (scrollable, flex-grow) + input bar (fixed bottom)
  - Header: agent name, session ID, reset button, new session button
  - Loading state while creating session

- `MessageList.tsx`:
  - Renders array of messages
  - Auto-scrolls to bottom on new message (useEffect + ref)
  - Empty state: "Send a message to start the conversation"

- `MessageBubble.tsx`:
  - User messages: right-aligned, accent colour background
  - Assistant messages: left-aligned, muted background
  - Timestamp below message (relative time — "just now", "2m ago")
  - Loading bubble (three dots animation) while waiting for response

- `MessageInput.tsx`:
  - Text input (or textarea for multi-line) + send button
  - Enter to send, Shift+Enter for newline
  - Disabled while waiting for response
  - Auto-focus on mount

### Module 7: Test Dashboard

**What:** Test set/case management, generation, run execution with polling, results view, run comparison.

**New files:**
```
src/
├── api/
│   └── testing.ts
├── hooks/
│   └── useTesting.ts
├── components/
│   └── testing/
│       ├── TestSetList.tsx
│       ├── TestCaseEditor.tsx
│       ├── TurnEditor.tsx
│       ├── TestGenerationForm.tsx
│       ├── TestRunPanel.tsx
│       ├── TestResultView.tsx
│       └── RunComparisonView.tsx
├── pages/
│   └── TestDashboardPage.tsx
```

**Implementation details:**

- `testing.ts`: all test API functions — createTestSet, listTestSets, createTestCase, listTestCases, generateTestCases, createTestRun, listTestRuns, getTestRun, listTestResults, getTestResult, compareRuns, listEvaluators
- `useTesting.ts`: TanStack hooks for all test operations. `useTestRun(runId)` with 2s refetch interval when status is "pending" or "running" (auto-stops on "completed"/"failed").

- `TestDashboardPage.tsx`:
  - Three-panel layout: left (test sets), centre (test cases for selected set), right (run panel / results)
  - Or tabbed: "Test Sets" | "Results" | "Compare"
  - **Decision:** Tabbed layout — simpler, less cluttered.

- `TestSetList.tsx`:
  - List of test sets for current agent
  - Each shows: name, description, case count, last run status
  - Create button, edit/delete actions
  - Click to select → shows test cases

- `TestCaseEditor.tsx`:
  - Form for creating/editing a test case
  - Name field
  - Turns list (ordered, add/remove)
  - Each turn rendered by TurnEditor

- `TurnEditor.tsx`:
  - User message textarea
  - Expected response textarea
  - Evaluator multi-select (checkboxes from available evaluators via `GET /api/evaluators`)
  - Drag handle for reordering (or up/down arrows)
  - Delete turn button

- `TestGenerationForm.tsx`:
  - Template textarea (Jinja2 template)
  - Persona list builder:
    - Each persona: name (text), traits (tag input), style (text)
    - Add/remove personas
  - Generate button → `generateTestCases(testSetId, { template, personas })`
  - Generated cases appear in test case list

- `TestRunPanel.tsx`:
  - Evaluator selector (multi-select from available)
  - "Run Tests" button → `createTestRun({ test_set_id, agent_id, evaluator_names })`
  - Run status display: pending (grey), running (blue spinner), completed (green), failed (red)
  - Progress: "Running... X of Y cases" (requires polling run detail — status only, no per-case progress from current API)
  - Run history list (previous runs for this test set)
  - Click run to view results

- `TestResultView.tsx`:
  - Summary: total cases, passed count, failed count, overall score
  - Per-case list:
    - Case name, status (pass/fail badge), scores per evaluator
    - Expandable row → shows transcript (user/assistant messages)
    - Score bars: green >=0.8, yellow >=0.5, red <0.5

- `RunComparisonView.tsx`:
  - Select baseline run and current run from dropdowns
  - Optional threshold input (default 0.1)
  - "Compare" button → `compareRuns({ baseline_run_id, current_run_id, thresholds })`
  - Results table: test_case_id, evaluator, baseline_score, current_score, diff, regression flag
  - Regressions highlighted red, improvements highlighted green
  - Summary: total regressions count

---

## 5. Files Affected

### New Files

**Frontend (all in `scripts/ui/`):**
- Build configuration: `index.html`, `package.json`, `tsconfig.json`, `tsconfig.node.json`, `vite.config.ts`, `tailwind.config.ts`, `postcss.config.js`, `components.json`
- `src/main.tsx`, `src/App.tsx`
- `src/api/` — client.ts, types.ts, agents.ts, graphs.ts, nodes.ts, edges.ts, knowledge.ts, prompts.ts, chat.ts, testing.ts
- `src/components/ui/` — shadcn components (button, input, textarea, dialog, toast, toaster, table, badge, tabs, dropdown-menu, select, card, separator, skeleton, scroll-area, tooltip)
- `src/components/layout/` — AppLayout.tsx, Sidebar.tsx
- `src/components/agents/` — AgentTable.tsx, AgentForm.tsx, AgentStatusBadge.tsx
- `src/components/graph/` — GraphCanvas.tsx, NodePalette.tsx, CustomNode.tsx, NodeConfigPanel.tsx, EdgeConfigDialog.tsx
- `src/components/knowledge/` — KnowledgeBaseList.tsx, FileUploadZone.tsx, DocumentList.tsx
- `src/components/prompts/` — PromptVersionList.tsx, PromptEditor.tsx, PromptPreview.tsx
- `src/components/chat/` — MessageList.tsx, MessageBubble.tsx, MessageInput.tsx
- `src/components/testing/` — TestSetList.tsx, TestCaseEditor.tsx, TurnEditor.tsx, TestGenerationForm.tsx, TestRunPanel.tsx, TestResultView.tsx, RunComparisonView.tsx
- `src/hooks/` — useAgents.ts, useGraph.ts, useKnowledge.ts, usePrompts.ts, useChat.ts, useTesting.ts
- `src/stores/ui.ts`
- `src/lib/utils.ts`
- `src/styles/globals.css`
- `src/pages/` — AgentListPage.tsx, AgentDetailLayout.tsx, GraphEditorPage.tsx, PromptManagerPage.tsx, KnowledgeManagerPage.tsx, ChatInterfacePage.tsx, TestDashboardPage.tsx

**Backend:**
- `scripts/core/knowledge/file_parser.py` — file format parsers
- `tests/unit/core/test_file_parser.py` — parser unit tests
- `tests/unit/api/test_knowledge_upload.py` — upload endpoint tests

### Modified Files

- `scripts/api/routers/knowledge.py` — add file upload endpoint
- `scripts/api/schemas/knowledge.py` — add upload-related schema if needed
- `scripts/api/routers/prompts.py` — add list endpoint `GET /api/prompts?agent_id=...`
- `scripts/api/schemas/prompts.py` — add PromptListResponse if needed
- `scripts/api/dependencies.py` — add upload directory config dependency
- `scripts/api/main.py` — mount static files serving for production builds (optional)
- `pyproject.toml` — add python-docx, PyPDF2, python-multipart
- `.gitignore` — add node_modules, dist, uploads directory

---

## 6. Dependencies

### Frontend Packages (npm)

- `react`, `react-dom` — UI library
- `react-router-dom` — client-side routing
- `@tanstack/react-query` — server state management
- `zustand` — client UI state
- `@xyflow/react` — React Flow graph editor
- `tailwindcss`, `postcss`, `autoprefixer` — CSS
- `@radix-ui/*` — headless UI primitives (via shadcn/ui)
- `lucide-react` — icons
- `class-variance-authority`, `clsx`, `tailwind-merge` — class utilities
- `typescript`, `@types/react`, `@types/react-dom` — type safety
- `vite`, `@vitejs/plugin-react` — build tool

### Backend Packages (Python — added to pyproject.toml)

- `python-docx` — DOCX text extraction
- `PyPDF2` — PDF text extraction
- `python-multipart` — FastAPI file upload support

### Environment Variables (New)

- `UPLOAD_DIR` — directory for saved uploaded files (default: `./uploads/`)

---

## 7. Execution Plan

```
Phase 1: Backend File Upload (TDD)     → Human approval required
Phase 2: Frontend Scaffold              → Human review required
Phase 3: Agent Management UI            → Human review required
Phase 4: Graph Editor                   → Human review required
Phase 5: Prompt Manager                 → Human review required
Phase 6: Knowledge Manager + Upload UI  → Human review required
Phase 7: Chat Interface                 → Human review required
Phase 8: Test Dashboard                 → Human review required
Phase 9: Polish + Integration           → Human sign-off required
```

**Phase 1: Backend File Upload (TDD)**
- Write failing tests (B1.1–B1.8, B2.1–B2.7)
- Implement file_parser.py
- Implement upload endpoint
- Add prompt list endpoint
- All backend tests green
- Quality gates: ruff, mypy, black

**Phase 2: Frontend Scaffold**
- Vite project init
- Install all dependencies
- Configure Tailwind, shadcn/ui, React Router, TanStack Query
- Build AppLayout + Sidebar
- API client base + types
- Dark mode theme
- Verify dev server + proxy to backend

**Phase 3: Agent Management UI**
- Agent API functions + hooks
- AgentListPage + AgentTable
- Create/edit/delete dialogs
- AgentDetailLayout with tab navigation
- Verify full CRUD cycle in browser

**Phase 4: Graph Editor**
- Graph/Node/Edge API functions + hooks
- GraphEditorPage layout
- NodePalette with drag-to-create
- GraphCanvas with React Flow
- CustomNode component
- NodeConfigPanel
- EdgeConfigDialog
- Validation overlay + compile button
- Verify: create nodes, draw edges, validate, compile

**Phase 5: Prompt Manager**
- Prompt API functions + hooks
- PromptManagerPage
- PromptVersionList (grouped by name)
- PromptEditor (create, activate, rollback)
- PromptPreview (render with variables)

**Phase 6: Knowledge Manager + Upload UI**
- Knowledge API functions + hooks
- KnowledgeManagerPage
- KnowledgeBaseList
- FileUploadZone (drag-and-drop)
- DocumentList with status badges
- Verify: upload file → document created → ingest → status ready

**Phase 7: Chat Interface**
- Chat API functions + hooks
- ChatInterfacePage
- MessageList + MessageBubble
- MessageInput
- Session management (create, reset, delete)
- Loading states, auto-scroll

**Phase 8: Test Dashboard**
- Testing API functions + hooks
- TestDashboardPage with tabs
- TestSetList, TestCaseEditor, TurnEditor
- TestGenerationForm
- TestRunPanel with polling
- TestResultView with expandable transcripts
- RunComparisonView with diff highlighting

**Phase 9: Polish + Integration**
- Cross-page navigation flows
- Error handling consistency (toasts, redirects)
- Empty states for all views
- Loading skeletons
- Theme consistency check
- Final visual polish

**Invocation:** "Run Phase [N]" or "Execute Phase [N]: [Name]"

---

## 8. Completion Criteria

- [ ] All backend tests passing (B1.1–B1.8, B2.1–B2.7 = 15 new tests)
- [ ] Backend quality gates pass: `ruff check scripts/ tests/`, `mypy scripts/ tests/`, `black --check scripts/ tests/`
- [ ] Combined backend test suite passes (all Layer 1–4b + new upload tests)
- [ ] Frontend builds without errors: `npm run build` in `scripts/ui/`
- [ ] All 7 pages render and are navigable
- [ ] Agent CRUD works end-to-end in browser
- [ ] Graph editor: create nodes (drag), draw edges, configure, validate, compile
- [ ] File upload: drag file → upload → document created → ingest → status updates
- [ ] Prompt manager: create version, activate, rollback, preview render
- [ ] Chat: create session, send messages, see responses, reset
- [ ] Test dashboard: create test set/cases, run tests, view results, compare runs
- [ ] Dark mode renders correctly across all pages
- [ ] All new files under 500 lines
- [ ] UK English throughout

---

## Phase Summary

```
Phase 1: Backend file upload + tests (TDD)    — 15 tests passing
Phase 2: Frontend scaffold                     — Dev server running, layout visible
Phase 3: Agent management                      — CRUD working in browser
Phase 4: Graph editor                          — Drag-and-drop nodes, edges, validate, compile
Phase 5: Prompt manager                        — Version management, render preview
Phase 6: Knowledge + upload                    — File upload, ingestion, status tracking
Phase 7: Chat interface                        — Conversation working
Phase 8: Test dashboard                        — Full testing workflow
Phase 9: Polish                                — Consistent UX, error handling, final review
```
