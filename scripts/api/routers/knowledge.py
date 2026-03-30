"""Knowledge base and document endpoints."""

import uuid as uuid_mod
from pathlib import Path
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, UploadFile
from fastapi.responses import JSONResponse

from scripts.api.dependencies import (
    get_document_repo,
    get_knowledge_pipeline,
    get_knowledge_repo,
    get_upload_dir,
)
from scripts.api.schemas.knowledge import (
    DocumentCreate,
    DocumentListResponse,
    DocumentResponse,
    KnowledgeBaseCreate,
    KnowledgeBaseListResponse,
    KnowledgeBaseResponse,
)
from scripts.core.knowledge.file_parser import SUPPORTED_EXTENSIONS, parse_file
from scripts.storage.exceptions import EntityNotFoundError

MAX_UPLOAD_SIZE = 10 * 1024 * 1024  # 10 MB

router = APIRouter(tags=["knowledge"])


@router.get(
    "/api/knowledge-bases",
    response_model=KnowledgeBaseListResponse,
)
def list_knowledge_bases(
    agent_id: UUID,
    repo: Any = Depends(get_knowledge_repo),
) -> dict[str, Any]:
    """List knowledge bases filtered by agent_id."""
    kbs = repo.list_by_agent_id(agent_id)
    return {"items": kbs, "total": len(kbs)}


@router.post(
    "/api/knowledge-bases",
    status_code=201,
    response_model=KnowledgeBaseResponse,
)
def create_knowledge_base(
    body: KnowledgeBaseCreate,
    repo: Any = Depends(get_knowledge_repo),
) -> Any:
    """Create a new knowledge base."""
    return repo.create(name=body.name, agent_id=body.agent_id)


@router.get(
    "/api/knowledge-bases/{kb_id}",
    response_model=KnowledgeBaseResponse,
)
def get_knowledge_base(
    kb_id: UUID,
    repo: Any = Depends(get_knowledge_repo),
) -> Any:
    """Get a knowledge base by ID."""
    kb = repo.get_by_id(kb_id)
    if kb is None:
        raise EntityNotFoundError(f"KnowledgeBase {kb_id} not found")
    return kb


@router.get(
    "/api/knowledge-bases/{kb_id}/documents",
    response_model=DocumentListResponse,
)
def list_documents(
    kb_id: UUID,
    doc_repo: Any = Depends(get_document_repo),
) -> dict[str, Any]:
    """List documents in a knowledge base."""
    docs = doc_repo.list_by_knowledge_base_id(kb_id)
    return {"items": docs, "total": len(docs)}


@router.post(
    "/api/knowledge-bases/{kb_id}/documents",
    status_code=201,
    response_model=DocumentResponse,
)
def create_document(
    kb_id: UUID,
    body: DocumentCreate,
    repo: Any = Depends(get_document_repo),
) -> Any:
    """Create a new document in a knowledge base."""
    return repo.create(
        name=body.name,
        source=body.source,
        knowledge_base_id=kb_id,
        status="pending",
    )


@router.post("/api/documents/{doc_id}/ingest")
def ingest_document(
    doc_id: UUID,
    pipeline: Any = Depends(get_knowledge_pipeline),
) -> dict[str, str]:
    """Trigger document ingestion pipeline."""
    pipeline.ingest(doc_id)
    return {"status": "ingested"}


@router.post(
    "/api/knowledge-bases/{kb_id}/documents/upload",
    status_code=201,
    response_model=DocumentResponse,
)
def upload_document(
    kb_id: UUID,
    file: UploadFile,
    auto_ingest: bool = False,
    doc_repo: Any = Depends(get_document_repo),
    pipeline: Any = Depends(get_knowledge_pipeline),
    upload_dir: Path = Depends(get_upload_dir),
) -> Any:
    """Upload a file, parse its content, and create a document record."""
    filename = file.filename or "unnamed"
    content = file.file.read()

    # Validate file size
    if len(content) > MAX_UPLOAD_SIZE:
        return JSONResponse(
            status_code=422,
            content={"detail": "File too large. Maximum size is 10 MB."},
        )

    # Validate not empty
    if not content:
        return JSONResponse(
            status_code=422,
            content={"detail": "File is empty."},
        )

    # Validate extension
    from pathlib import PurePosixPath

    ext = PurePosixPath(filename).suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        return JSONResponse(
            status_code=422,
            content={"detail": f"Unsupported file type: {ext}"},
        )

    # Parse file content
    parsed_text = parse_file(filename, content)

    # Save parsed text to disk
    saved_filename = f"{uuid_mod.uuid4()}.txt"
    saved_path = upload_dir / saved_filename
    saved_path.write_text(parsed_text)

    # Create document record
    document = doc_repo.create(
        name=filename,
        source=str(saved_path),
        knowledge_base_id=kb_id,
        status="pending",
    )

    # Optionally trigger ingestion
    if auto_ingest:
        pipeline.ingest(document.id)

    return document
