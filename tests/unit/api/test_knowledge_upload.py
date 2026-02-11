"""Tests for file upload endpoint (T2.1–T2.11)."""

import io
import uuid
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from fastapi.testclient import TestClient
from scripts.api.main import create_app


def _make_document(
    name: str = "test-doc.txt",
    kb_id: uuid.UUID | None = None,
    knowledge_base_id: uuid.UUID | None = None,
    doc_id: uuid.UUID | None = None,
    status: str = "pending",
    source: str = "/path/test-doc.txt",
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


class StubDocumentRepo:
    def __init__(self) -> None:
        self.create_calls: list[dict[str, Any]] = []

    def create(self, **kwargs: Any) -> Any:
        self.create_calls.append(kwargs)
        accepted = {"name", "source", "knowledge_base_id", "status"}
        return _make_document(**{k: v for k, v in kwargs.items() if k in accepted})

    def get_by_id(self, id: uuid.UUID, include_deleted: bool = False) -> Any:
        return None


class StubKnowledgeRepo:
    def __init__(self) -> None:
        pass

    def get_by_id(self, id: uuid.UUID, include_deleted: bool = False) -> Any:
        return SimpleNamespace(id=id, name="test-kb")


class StubPipeline:
    def __init__(self) -> None:
        self.ingest_calls: list[uuid.UUID] = []

    def ingest(self, document_id: uuid.UUID) -> None:
        self.ingest_calls.append(document_id)


def _create_test_client(
    document_repo=None,
    knowledge_repo=None,
    pipeline=None,
    upload_dir=None,
) -> TestClient:
    app = create_app()

    from scripts.api.dependencies import (
        get_document_repo,
        get_knowledge_pipeline,
        get_knowledge_repo,
    )

    if document_repo is not None:
        app.dependency_overrides[get_document_repo] = lambda: document_repo

    if knowledge_repo is not None:
        app.dependency_overrides[get_knowledge_repo] = lambda: knowledge_repo

    if pipeline is not None:
        app.dependency_overrides[get_knowledge_pipeline] = lambda: pipeline

    if upload_dir is not None:
        from scripts.api.dependencies import get_upload_dir

        app.dependency_overrides[get_upload_dir] = lambda: upload_dir

    return TestClient(app)


class TestUploadAcceptsTxt:
    """T2.1: Upload endpoint accepts .txt file and returns 201."""

    def test_upload_txt_returns_201(self, tmp_path):
        doc_repo = StubDocumentRepo()
        kb_repo = StubKnowledgeRepo()
        pipeline = StubPipeline()
        client = _create_test_client(
            document_repo=doc_repo,
            knowledge_repo=kb_repo,
            pipeline=pipeline,
            upload_dir=tmp_path,
        )
        kb_id = uuid.uuid4()

        response = client.post(
            f"/api/knowledge-bases/{kb_id}/documents/upload",
            files={"file": ("readme.txt", b"Hello world", "text/plain")},
        )

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "readme.txt"
        assert data["status"] == "pending"


class TestUploadSavesToDisk:
    """T2.2: Upload endpoint saves parsed content to file path."""

    def test_saves_parsed_content_to_upload_dir(self, tmp_path):
        doc_repo = StubDocumentRepo()
        kb_repo = StubKnowledgeRepo()
        pipeline = StubPipeline()
        client = _create_test_client(
            document_repo=doc_repo,
            knowledge_repo=kb_repo,
            pipeline=pipeline,
            upload_dir=tmp_path,
        )
        kb_id = uuid.uuid4()

        client.post(
            f"/api/knowledge-bases/{kb_id}/documents/upload",
            files={"file": ("readme.txt", b"Hello world", "text/plain")},
        )

        assert len(doc_repo.create_calls) == 1
        source_path = doc_repo.create_calls[0]["source"]
        assert Path(source_path).exists()
        assert Path(source_path).read_text() == "Hello world"


class TestUploadRejectsUnsupported:
    """T2.3: Upload endpoint rejects unsupported file type with 422."""

    def test_rejects_exe_file(self, tmp_path):
        doc_repo = StubDocumentRepo()
        kb_repo = StubKnowledgeRepo()
        pipeline = StubPipeline()
        client = _create_test_client(
            document_repo=doc_repo,
            knowledge_repo=kb_repo,
            pipeline=pipeline,
            upload_dir=tmp_path,
        )
        kb_id = uuid.uuid4()

        response = client.post(
            f"/api/knowledge-bases/{kb_id}/documents/upload",
            files={"file": ("script.exe", b"MZ...", "application/octet-stream")},
        )

        assert response.status_code == 422
        assert "unsupported" in response.json()["detail"].lower()


class TestUploadRejectsOversized:
    """T2.4: Upload endpoint rejects file exceeding size limit with 422."""

    def test_rejects_file_over_10mb(self, tmp_path):
        doc_repo = StubDocumentRepo()
        kb_repo = StubKnowledgeRepo()
        pipeline = StubPipeline()
        client = _create_test_client(
            document_repo=doc_repo,
            knowledge_repo=kb_repo,
            pipeline=pipeline,
            upload_dir=tmp_path,
        )
        kb_id = uuid.uuid4()
        big_content = b"x" * (10 * 1024 * 1024 + 1)

        response = client.post(
            f"/api/knowledge-bases/{kb_id}/documents/upload",
            files={"file": ("big.txt", big_content, "text/plain")},
        )

        assert response.status_code == 422
        assert "too large" in response.json()["detail"].lower()


class TestUploadRejectsEmpty:
    """T2.5: Upload endpoint rejects empty file with 422."""

    def test_rejects_empty_file(self, tmp_path):
        doc_repo = StubDocumentRepo()
        kb_repo = StubKnowledgeRepo()
        pipeline = StubPipeline()
        client = _create_test_client(
            document_repo=doc_repo,
            knowledge_repo=kb_repo,
            pipeline=pipeline,
            upload_dir=tmp_path,
        )
        kb_id = uuid.uuid4()

        response = client.post(
            f"/api/knowledge-bases/{kb_id}/documents/upload",
            files={"file": ("empty.txt", b"", "text/plain")},
        )

        assert response.status_code == 422
        assert "empty" in response.json()["detail"].lower()


class TestUploadAutoIngest:
    """T2.6: Upload endpoint auto-triggers ingestion when auto_ingest=true."""

    def test_triggers_pipeline_ingest(self, tmp_path):
        doc_repo = StubDocumentRepo()
        kb_repo = StubKnowledgeRepo()
        pipeline = StubPipeline()
        client = _create_test_client(
            document_repo=doc_repo,
            knowledge_repo=kb_repo,
            pipeline=pipeline,
            upload_dir=tmp_path,
        )
        kb_id = uuid.uuid4()

        response = client.post(
            f"/api/knowledge-bases/{kb_id}/documents/upload?auto_ingest=true",
            files={"file": ("readme.txt", b"Hello world", "text/plain")},
        )

        assert response.status_code == 201
        assert len(pipeline.ingest_calls) == 1


class TestUploadNoAutoIngest:
    """T2.7: Upload endpoint does not trigger ingestion by default."""

    def test_does_not_trigger_pipeline(self, tmp_path):
        doc_repo = StubDocumentRepo()
        kb_repo = StubKnowledgeRepo()
        pipeline = StubPipeline()
        client = _create_test_client(
            document_repo=doc_repo,
            knowledge_repo=kb_repo,
            pipeline=pipeline,
            upload_dir=tmp_path,
        )
        kb_id = uuid.uuid4()

        response = client.post(
            f"/api/knowledge-bases/{kb_id}/documents/upload",
            files={"file": ("readme.txt", b"Hello world", "text/plain")},
        )

        assert response.status_code == 201
        assert len(pipeline.ingest_calls) == 0


class TestUploadDocx:
    """T2.8: Upload endpoint accepts .docx file."""

    def test_accepts_docx_file(self, tmp_path):
        from docx import Document

        doc = Document()
        doc.add_paragraph("Test content")
        buf = io.BytesIO()
        doc.save(buf)
        docx_bytes = buf.getvalue()

        doc_repo = StubDocumentRepo()
        kb_repo = StubKnowledgeRepo()
        pipeline = StubPipeline()
        client = _create_test_client(
            document_repo=doc_repo,
            knowledge_repo=kb_repo,
            pipeline=pipeline,
            upload_dir=tmp_path,
        )
        kb_id = uuid.uuid4()

        response = client.post(
            f"/api/knowledge-bases/{kb_id}/documents/upload",
            files={
                "file": (
                    "report.docx",
                    docx_bytes,
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
            },
        )

        assert response.status_code == 201
        assert response.json()["name"] == "report.docx"


class TestUploadPdf:
    """T2.9: Upload endpoint accepts .pdf file."""

    def test_accepts_pdf_file(self, tmp_path):
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas

        buf = io.BytesIO()
        c = canvas.Canvas(buf, pagesize=A4)
        c.drawString(72, 720, "Test PDF content")
        c.save()
        pdf_bytes = buf.getvalue()

        doc_repo = StubDocumentRepo()
        kb_repo = StubKnowledgeRepo()
        pipeline = StubPipeline()
        client = _create_test_client(
            document_repo=doc_repo,
            knowledge_repo=kb_repo,
            pipeline=pipeline,
            upload_dir=tmp_path,
        )
        kb_id = uuid.uuid4()

        response = client.post(
            f"/api/knowledge-bases/{kb_id}/documents/upload",
            files={"file": ("manual.pdf", pdf_bytes, "application/pdf")},
        )

        assert response.status_code == 201
        assert response.json()["name"] == "manual.pdf"


class TestUploadCsv:
    """T2.10: Upload endpoint accepts .csv file."""

    def test_accepts_csv_file(self, tmp_path):
        doc_repo = StubDocumentRepo()
        kb_repo = StubKnowledgeRepo()
        pipeline = StubPipeline()
        client = _create_test_client(
            document_repo=doc_repo,
            knowledge_repo=kb_repo,
            pipeline=pipeline,
            upload_dir=tmp_path,
        )
        kb_id = uuid.uuid4()

        response = client.post(
            f"/api/knowledge-bases/{kb_id}/documents/upload",
            files={"file": ("data.csv", b"name,age\nAlice,30", "text/csv")},
        )

        assert response.status_code == 201


class TestUploadJson:
    """T2.11: Upload endpoint accepts .json file."""

    def test_accepts_json_file(self, tmp_path):
        doc_repo = StubDocumentRepo()
        kb_repo = StubKnowledgeRepo()
        pipeline = StubPipeline()
        client = _create_test_client(
            document_repo=doc_repo,
            knowledge_repo=kb_repo,
            pipeline=pipeline,
            upload_dir=tmp_path,
        )
        kb_id = uuid.uuid4()

        response = client.post(
            f"/api/knowledge-bases/{kb_id}/documents/upload",
            files={
                "file": (
                    "config.json",
                    b'{"key": "value"}',
                    "application/json",
                )
            },
        )

        assert response.status_code == 201
