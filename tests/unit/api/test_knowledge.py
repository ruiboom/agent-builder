"""Tests for Knowledge base and Document router."""

import uuid
from datetime import UTC, datetime
from types import SimpleNamespace
from typing import Any

from fastapi.testclient import TestClient
from scripts.api.main import create_app


def _make_kb(
    name: str = "test-kb",
    agent_id: uuid.UUID | None = None,
    kb_id: uuid.UUID | None = None,
) -> SimpleNamespace:
    return SimpleNamespace(
        id=kb_id or uuid.uuid4(),
        name=name,
        description=None,
        agent_id=agent_id or uuid.uuid4(),
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
        deleted_at=None,
    )


def _make_document(
    name: str = "test-doc.md",
    kb_id: uuid.UUID | None = None,
    knowledge_base_id: uuid.UUID | None = None,
    doc_id: uuid.UUID | None = None,
    source: str = "/path/test-doc.md",
    status: str = "pending",
) -> SimpleNamespace:
    return SimpleNamespace(
        id=doc_id or uuid.uuid4(),
        knowledge_base_id=knowledge_base_id or kb_id or uuid.uuid4(),
        name=name,
        source=source,
        status=status,
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
        deleted_at=None,
    )


class StubKnowledgeRepo:
    def __init__(self, kbs: list[Any] | None = None) -> None:
        self._kbs = {kb.id: kb for kb in (kbs or [])}

    def create(self, **kwargs: Any) -> Any:
        kb = _make_kb(**kwargs)
        self._kbs[kb.id] = kb
        return kb

    def get_by_id(self, id: uuid.UUID, include_deleted: bool = False) -> Any:
        return self._kbs.get(id)

    def list(self, limit=None, offset=None, include_deleted=False) -> list:
        return list(self._kbs.values())


class StubDocumentRepo:
    def __init__(self, docs: list[Any] | None = None) -> None:
        self._docs = {d.id: d for d in (docs or [])}

    def create(self, **kwargs: Any) -> Any:
        doc = _make_document(**kwargs)
        self._docs[doc.id] = doc
        return doc

    def get_by_id(self, id: uuid.UUID, include_deleted: bool = False) -> Any:
        return self._docs.get(id)


class StubPipeline:
    def __init__(self, should_fail: bool = False) -> None:
        self._should_fail = should_fail
        self.ingest_called = False

    def ingest(self, document_id: uuid.UUID) -> None:
        self.ingest_called = True
        if self._should_fail:
            from scripts.storage.exceptions import EntityNotFoundError

            raise EntityNotFoundError(f"Document {document_id} not found")


def _create_test_client(
    knowledge_repo=None, document_repo=None, pipeline=None
) -> TestClient:
    app = create_app()

    if knowledge_repo is not None:
        from scripts.api.dependencies import get_knowledge_repo

        app.dependency_overrides[get_knowledge_repo] = lambda: knowledge_repo

    if document_repo is not None:
        from scripts.api.dependencies import get_document_repo

        app.dependency_overrides[get_document_repo] = lambda: document_repo

    if pipeline is not None:
        from scripts.api.dependencies import get_knowledge_pipeline

        app.dependency_overrides[get_knowledge_pipeline] = lambda: pipeline

    return TestClient(app)


class TestKnowledgeBaseCRUD:
    """Tests 8.1-8.2: KnowledgeBase endpoints."""

    def test_creates_kb_returns_201(self):
        """Test 8.1: POST /api/knowledge-bases creates KB."""
        repo = StubKnowledgeRepo()
        client = _create_test_client(knowledge_repo=repo)

        response = client.post(
            "/api/knowledge-bases",
            json={"name": "docs-kb", "agent_id": str(uuid.uuid4())},
        )

        assert response.status_code == 201
        assert response.json()["name"] == "docs-kb"

    def test_get_kb_returns_detail(self):
        """Test 8.2: GET /api/knowledge-bases/{id} returns KB."""
        kb = _make_kb(name="my-kb")
        repo = StubKnowledgeRepo(kbs=[kb])
        client = _create_test_client(knowledge_repo=repo)

        response = client.get(f"/api/knowledge-bases/{kb.id}")

        assert response.status_code == 200
        assert response.json()["name"] == "my-kb"


class TestDocumentEndpoints:
    """Tests 8.3-8.5: Document endpoints."""

    def test_creates_document_returns_201(self):
        """Test 8.3: POST /api/knowledge-bases/{kb_id}/documents creates doc."""
        doc_repo = StubDocumentRepo()
        client = _create_test_client(document_repo=doc_repo)
        kb_id = uuid.uuid4()

        response = client.post(
            f"/api/knowledge-bases/{kb_id}/documents",
            json={"name": "guide.md", "source": "/path/guide.md"},
        )

        assert response.status_code == 201
        assert response.json()["status"] == "pending"

    def test_ingest_triggers_pipeline(self):
        """Test 8.4: POST /api/documents/{id}/ingest triggers pipeline."""
        doc = _make_document()
        doc_repo = StubDocumentRepo(docs=[doc])
        pipeline = StubPipeline()
        client = _create_test_client(document_repo=doc_repo, pipeline=pipeline)

        response = client.post(f"/api/documents/{doc.id}/ingest")

        assert response.status_code == 200
        assert pipeline.ingest_called

    def test_ingest_returns_404_for_missing_document(self):
        """Test 8.5: Ingest returns 404 for missing doc."""
        pipeline = StubPipeline(should_fail=True)
        doc_repo = StubDocumentRepo()
        client = _create_test_client(document_repo=doc_repo, pipeline=pipeline)

        response = client.post(f"/api/documents/{uuid.uuid4()}/ingest")

        assert response.status_code == 404
