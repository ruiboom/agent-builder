# Layer 4c: React Frontend — Test Specification

**Planning doc**: `/planning/layer4c-react-frontend-plan.md`
**Status**: Approved

---

## Pre-Approval Checklist

Before requesting human approval, verify:

- [x] **Traceability**: All backend behaviours from plan mapped to test scenarios with bidirectional references
- [x] **No orphans**: Every scenario references a behaviour in the plan
- [x] **No duplicates**: All scenarios test distinct behaviours — no semantic overlaps
- [x] **Coverage scope**: Happy paths, error paths, and boundary conditions covered for each module
- [x] **Rules alignment**: All assertions test real behaviour, no placeholders, no test-only production methods
- [x] **Frontend exclusion**: No frontend tests per user decision — only backend additions tested

**Approved by**: Human

### Progress Gate

```
IF this document is not approved
  → STOP. "Awaiting human approval of test manifest."

VALID: Continue.
```

---

## Scope

Layer 4c is primarily a frontend layer. Per user decision, **no frontend tests** are included. This test manifest covers only the **backend additions** required to support the frontend:

1. **File parser** — `scripts/core/knowledge/file_parser.py` (new module)
2. **File upload endpoint** — `POST /api/knowledge-bases/{kb_id}/documents/upload` (new endpoint)
3. **Prompt list endpoint** — `GET /api/prompts?agent_id=...` (new endpoint)

Frontend code (`scripts/ui/`) is tested manually via browser during development.

---

## Coverage Target

This iteration targets the following new modules:

- `scripts/core/knowledge/file_parser.py` — File format parsers (txt, csv, json, docx, pdf)
- `scripts/api/routers/knowledge.py` — File upload endpoint (addition to existing router)
- `scripts/api/routers/prompts.py` — Prompt list endpoint (addition to existing router)

---

## Test Scenarios

### Module: `scripts/core/knowledge/file_parser.py`

**Test file**: `tests/unit/core/test_file_parser.py`

#### Test 1.1: parse_txt extracts text content from bytes

**Plan Reference:** Module 4 — File parser dispatches to txt parser
**Complexity:** Low — pure function, decode bytes to string

**Description:** The txt parser decodes UTF-8 bytes to a text string.

**Setup:**
- Bytes content: `b"Hello world\nSecond line"`

**Input:**
- `parse_file("document.txt", content)`

**Expected Output:**
- Returns `"Hello world\nSecond line"`

---

#### Test 1.2: parse_csv extracts rows as formatted text

**Plan Reference:** Module 4 — File parser dispatches to csv parser
**Complexity:** Low — pure function, csv reader on bytes

**Description:** The csv parser reads CSV content and returns all rows formatted as readable text.

**Setup:**
- Bytes content: `b"name,age\nAlice,30\nBob,25"`

**Input:**
- `parse_file("data.csv", content)`

**Expected Output:**
- Returns text containing "name", "age", "Alice", "30", "Bob", "25"
- Each row is present in the output

---

#### Test 1.3: parse_json returns pretty-printed JSON string

**Plan Reference:** Module 4 — File parser dispatches to json parser
**Complexity:** Low — pure function, json.loads then json.dumps with indent

**Description:** The json parser parses JSON bytes and returns a pretty-printed string representation.

**Setup:**
- Bytes content: `b'{"key": "value", "count": 42}'`

**Input:**
- `parse_file("config.json", content)`

**Expected Output:**
- Returns pretty-printed JSON string containing "key", "value", "count", "42"
- Output is valid JSON when parsed back

---

#### Test 1.4: parse_docx extracts paragraph text

**Plan Reference:** Module 4 — File parser dispatches to docx parser
**Complexity:** Medium — requires creating a real .docx in memory with python-docx

**Description:** The docx parser extracts text from all paragraphs in a Word document.

**Setup:**
- Create a .docx document in memory using python-docx with 2 paragraphs: "First paragraph" and "Second paragraph"
- Write to BytesIO, get bytes

**Input:**
- `parse_file("report.docx", content)`

**Expected Output:**
- Returns text containing "First paragraph" and "Second paragraph"

---

#### Test 1.5: parse_pdf extracts page text

**Plan Reference:** Module 4 — File parser dispatches to pdf parser
**Complexity:** Medium — requires a valid PDF fixture or in-memory generation

**Description:** The pdf parser extracts text from all pages of a PDF document.

**Setup:**
- Use a minimal PDF fixture file with known text content, OR
- Create a simple PDF in memory using reportlab/fpdf with text "Test PDF content"
- Read bytes from the PDF

**Input:**
- `parse_file("manual.pdf", content)`

**Expected Output:**
- Returns text containing "Test PDF content" (or fixture text)

---

#### Test 1.6: parse_file raises ValueError for unsupported extension

**Plan Reference:** Module 4 — File parser rejects unsupported formats
**Complexity:** Low — error path, extension check

**Description:** Calling parse_file with an unsupported file extension raises ValueError.

**Setup:**
- Bytes content: `b"some content"`

**Input:**
- `parse_file("malware.exe", content)`

**Expected Output:**
- Raises `ValueError` with message containing "Unsupported file type"

---

#### Test 1.7: parse_file raises ValueError for empty content

**Plan Reference:** Module 4 — File parser rejects empty files
**Complexity:** Low — error path, empty bytes check

**Description:** Calling parse_file with empty bytes raises ValueError.

**Setup:**
- Bytes content: `b""`

**Input:**
- `parse_file("empty.txt", content)`

**Expected Output:**
- Raises `ValueError` with message containing "empty" (case-insensitive)

---

#### Test 1.8: parse_file handles .txt extension case-insensitively

**Plan Reference:** Module 4 — File parser extension matching
**Complexity:** Low — boundary condition

**Description:** File extensions are matched case-insensitively (e.g., .TXT, .Pdf).

**Setup:**
- Bytes content: `b"Hello"`

**Input:**
- `parse_file("DOCUMENT.TXT", content)`

**Expected Output:**
- Returns `"Hello"` (dispatched to txt parser, not rejected)

---

#### Test 1.9: parse_csv handles CSV with no header row

**Plan Reference:** Module 4 — CSV parser edge case
**Complexity:** Low — boundary condition

**Description:** CSV content without a header row is still parsed as rows of text.

**Setup:**
- Bytes content: `b"Alice,30\nBob,25"`

**Input:**
- `parse_file("data.csv", content)`

**Expected Output:**
- Returns text containing "Alice", "30", "Bob", "25"

---

#### Test 1.10: parse_json raises ValueError for invalid JSON

**Plan Reference:** Module 4 — JSON parser error handling
**Complexity:** Low — error path

**Description:** Invalid JSON content raises ValueError.

**Setup:**
- Bytes content: `b"{invalid json}"`

**Input:**
- `parse_file("bad.json", content)`

**Expected Output:**
- Raises `ValueError` with message indicating JSON parse failure

---

### Module: `scripts/api/routers/knowledge.py` (file upload endpoint)

**Test file**: `tests/unit/api/test_knowledge_upload.py`

#### Test 2.1: Upload endpoint accepts .txt file and returns 201

**Plan Reference:** Module 4 — File upload endpoint creates document
**Complexity:** Medium — TestClient with multipart form data, stub repos

**Description:** Uploading a .txt file creates a document record and returns 201 with document response.

**Setup:**
- TestClient with stub document repo and stub knowledge repo
- Stub document repo's `create()` returns a fake Document object

**Input:**
- `POST /api/knowledge-bases/{kb_id}/documents/upload` with multipart file: `("file", ("readme.txt", b"Hello world", "text/plain"))`

**Expected Output:**
- Status code 201
- Response contains document name matching original filename
- Response contains status "pending"

---

#### Test 2.2: Upload endpoint saves parsed content to file path

**Plan Reference:** Module 4 — Upload endpoint saves parsed text to disk
**Complexity:** Medium — verify file creation via tmp_path or mock

**Description:** The upload endpoint parses the file content and saves it to disk, setting the document's `source` field to the saved file path.

**Setup:**
- TestClient with stub repos
- Configure upload directory to a tmp_path
- Upload a .txt file with known content

**Input:**
- `POST /api/knowledge-bases/{kb_id}/documents/upload` with .txt file

**Expected Output:**
- Stub document repo's `create()` called with `source` pointing to a file in the upload directory
- The file at that path contains the parsed text content

---

#### Test 2.3: Upload endpoint rejects unsupported file type with 422

**Plan Reference:** Module 4 — Upload rejects unsupported formats
**Complexity:** Low — error path

**Description:** Uploading a file with an unsupported extension returns 422.

**Setup:**
- TestClient with stub repos

**Input:**
- `POST /api/knowledge-bases/{kb_id}/documents/upload` with file: `("file", ("script.exe", b"MZ...", "application/octet-stream"))`

**Expected Output:**
- Status code 422
- Response body contains error message about unsupported file type

---

#### Test 2.4: Upload endpoint rejects file exceeding size limit with 422

**Plan Reference:** Module 4 — Upload rejects oversized files
**Complexity:** Low — error path with large bytes

**Description:** Uploading a file larger than 10MB returns 422.

**Setup:**
- TestClient with stub repos

**Input:**
- `POST /api/knowledge-bases/{kb_id}/documents/upload` with file: `("file", ("big.txt", b"x" * (10 * 1024 * 1024 + 1), "text/plain"))`

**Expected Output:**
- Status code 422
- Response body contains error message about file size

---

#### Test 2.5: Upload endpoint rejects empty file with 422

**Plan Reference:** Module 4 — Upload rejects empty files
**Complexity:** Low — error path

**Description:** Uploading a zero-byte file returns 422.

**Setup:**
- TestClient with stub repos

**Input:**
- `POST /api/knowledge-bases/{kb_id}/documents/upload` with file: `("file", ("empty.txt", b"", "text/plain"))`

**Expected Output:**
- Status code 422
- Response body contains error message about empty file

---

#### Test 2.6: Upload endpoint auto-triggers ingestion when auto_ingest=true

**Plan Reference:** Module 4 — Upload with auto-ingest option
**Complexity:** Medium — verify pipeline.ingest called

**Description:** When `auto_ingest=true` query parameter is set, the upload endpoint triggers the knowledge pipeline after creating the document.

**Setup:**
- TestClient with stub repos and stub pipeline (spy on ingest calls)

**Input:**
- `POST /api/knowledge-bases/{kb_id}/documents/upload?auto_ingest=true` with .txt file

**Expected Output:**
- Status code 201
- Pipeline's `ingest()` method called with the created document's ID

---

#### Test 2.7: Upload endpoint does not trigger ingestion by default

**Plan Reference:** Module 4 — Upload auto_ingest defaults to false
**Complexity:** Low — verify pipeline NOT called

**Description:** Without `auto_ingest=true`, the upload endpoint does not trigger ingestion.

**Setup:**
- TestClient with stub repos and stub pipeline

**Input:**
- `POST /api/knowledge-bases/{kb_id}/documents/upload` with .txt file (no auto_ingest param)

**Expected Output:**
- Status code 201
- Pipeline's `ingest()` method NOT called

---

#### Test 2.8: Upload endpoint accepts .docx file

**Plan Reference:** Module 4 — Upload supports docx format
**Complexity:** Medium — requires valid .docx bytes

**Description:** Uploading a .docx file succeeds and creates a document record.

**Setup:**
- TestClient with stub repos
- Create valid .docx bytes using python-docx (in-memory document with paragraph text)

**Input:**
- `POST /api/knowledge-bases/{kb_id}/documents/upload` with .docx file

**Expected Output:**
- Status code 201
- Document created with original filename

---

#### Test 2.9: Upload endpoint accepts .pdf file

**Plan Reference:** Module 4 — Upload supports pdf format
**Complexity:** Medium — requires valid PDF bytes

**Description:** Uploading a .pdf file succeeds and creates a document record.

**Setup:**
- TestClient with stub repos
- Use a minimal PDF fixture or generate one in memory

**Input:**
- `POST /api/knowledge-bases/{kb_id}/documents/upload` with .pdf file

**Expected Output:**
- Status code 201
- Document created with original filename

---

#### Test 2.10: Upload endpoint accepts .csv file

**Plan Reference:** Module 4 — Upload supports csv format
**Complexity:** Low — simple bytes

**Description:** Uploading a .csv file succeeds and creates a document record.

**Setup:**
- TestClient with stub repos

**Input:**
- `POST /api/knowledge-bases/{kb_id}/documents/upload` with file: `("file", ("data.csv", b"name,age\nAlice,30", "text/csv"))`

**Expected Output:**
- Status code 201

---

#### Test 2.11: Upload endpoint accepts .json file

**Plan Reference:** Module 4 — Upload supports json format
**Complexity:** Low — simple bytes

**Description:** Uploading a .json file succeeds and creates a document record.

**Setup:**
- TestClient with stub repos

**Input:**
- `POST /api/knowledge-bases/{kb_id}/documents/upload` with file: `("file", ("config.json", b'{"key": "value"}', "application/json"))`

**Expected Output:**
- Status code 201

---

### Module: `scripts/api/routers/prompts.py` (list endpoint)

**Test file**: `tests/unit/api/test_prompts_list.py`

#### Test 3.1: GET /api/prompts returns prompts filtered by agent_id

**Plan Reference:** Module 5 — Prompt list endpoint for frontend
**Complexity:** Medium — TestClient with stub repo returning filtered results

**Description:** The list endpoint returns prompts filtered by the `agent_id` query parameter.

**Setup:**
- TestClient with stub prompt repo
- Stub repo returns 3 prompts for agent-A, 2 for agent-B

**Input:**
- `GET /api/prompts?agent_id={agent_a_id}`

**Expected Output:**
- Status code 200
- Response contains `items` with 3 prompts
- Response contains `total: 3`
- All returned prompts have `agent_id` matching agent-A

---

#### Test 3.2: GET /api/prompts returns empty list when no prompts exist for agent

**Plan Reference:** Module 5 — Prompt list edge case
**Complexity:** Low — empty result

**Description:** The list endpoint returns an empty list when no prompts exist for the specified agent.

**Setup:**
- TestClient with stub prompt repo returning empty list

**Input:**
- `GET /api/prompts?agent_id={random_uuid}`

**Expected Output:**
- Status code 200
- Response contains `items: []` and `total: 0`

---

#### Test 3.3: GET /api/prompts returns 422 when agent_id missing

**Plan Reference:** Module 5 — Prompt list requires agent_id
**Complexity:** Low — validation error

**Description:** The list endpoint requires `agent_id` query parameter. Omitting it returns 422.

**Setup:**
- TestClient with stub prompt repo

**Input:**
- `GET /api/prompts` (no query parameters)

**Expected Output:**
- Status code 422
- Response contains validation error about missing agent_id

---

#### Test 3.4: GET /api/prompts returns all versions grouped correctly

**Plan Reference:** Module 5 — Prompt list returns all versions
**Complexity:** Medium — multiple versions of same prompt name

**Description:** The list endpoint returns all versions of prompts for an agent, including inactive versions.

**Setup:**
- TestClient with stub prompt repo
- Stub repo returns 3 prompts: same name, versions 1 (inactive), 2 (inactive), 3 (active)

**Input:**
- `GET /api/prompts?agent_id={agent_id}`

**Expected Output:**
- Status code 200
- Response contains `items` with 3 prompts
- Items include both active and inactive versions

---

## Coverage Matrix

| Behaviour | Scenarios | Complexity | Status |
|-----------|-----------|------------|--------|
| B1: txt parsing | T1.1 | Low | Pending |
| B2: csv parsing | T1.2 | Low | Pending |
| B3: json parsing | T1.3 | Low | Pending |
| B4: docx parsing | T1.4 | Medium | Pending |
| B5: pdf parsing | T1.5 | Medium | Pending |
| B6: unsupported extension | T1.6 | Low | Pending |
| B7: empty file rejection | T1.7 | Low | Pending |
| B8: case-insensitive extension | T1.8 | Low | Pending |
| B9: csv no header | T1.9 | Low | Pending |
| B10: invalid json | T1.10 | Low | Pending |
| B11: upload txt 201 | T2.1 | Medium | Pending |
| B12: upload saves to disk | T2.2 | Medium | Pending |
| B13: upload rejects unsupported | T2.3 | Low | Pending |
| B14: upload rejects oversized | T2.4 | Low | Pending |
| B15: upload rejects empty | T2.5 | Low | Pending |
| B16: upload auto-ingest | T2.6 | Medium | Pending |
| B17: upload no auto-ingest | T2.7 | Low | Pending |
| B18: upload docx | T2.8 | Medium | Pending |
| B19: upload pdf | T2.9 | Medium | Pending |
| B20: upload csv | T2.10 | Low | Pending |
| B21: upload json | T2.11 | Low | Pending |
| B22: prompt list filtered | T3.1 | Medium | Pending |
| B23: prompt list empty | T3.2 | Low | Pending |
| B24: prompt list missing param | T3.3 | Low | Pending |
| B25: prompt list all versions | T3.4 | Medium | Pending |

**Complexity summary:** 14 Low, 9 Medium, 0 High

**Total test count:** 25

---

## Test Execution Order

1. **File parser unit tests** (T1.1–T1.10) — pure functions, no dependencies
2. **Prompt list endpoint tests** (T3.1–T3.4) — TestClient with stubs, independent of file upload
3. **File upload endpoint tests** (T2.1–T2.11) — TestClient with stubs, depends on file parser

---

## Notes for Implementation

- **Docx test fixtures:** Create .docx documents in-memory using `python-docx` library. Write `Document()` with paragraphs to `BytesIO`, read bytes for test input.
- **PDF test fixtures:** Either use a minimal hardcoded PDF byte string, or create a simple PDF using `reportlab` or `fpdf2` in the test setup. If neither is available, use a fixture file checked into the repo at `tests/fixtures/sample.pdf`.
- **Upload directory in tests:** Use pytest's `tmp_path` fixture for upload directory configuration. Override the upload directory dependency to point to `tmp_path`.
- **Stub repos for upload tests:** Reuse existing stub patterns from `tests/unit/api/test_knowledge.py`. The upload endpoint requires both `DocumentRepository` and `KnowledgePipeline` stubs.
- **Prompt list stub repo:** Add a `list_by_agent_id(agent_id)` method to the stub `PromptRepository` or use a spy pattern.
- **Multipart file upload in TestClient:** Use `httpx`'s `files` parameter: `client.post(url, files={"file": ("name.txt", b"content", "text/plain")})`.
- **No frontend tests:** All frontend code (`scripts/ui/`) is excluded from this test manifest. Manual browser testing during development.
