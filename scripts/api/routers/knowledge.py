"""Knowledge base and document endpoints."""

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends

from scripts.api.dependencies import (
    get_document_repo,
    get_knowledge_pipeline,
    get_knowledge_repo,
)
from scripts.api.schemas.knowledge import (
    DocumentCreate,
    DocumentResponse,
    KnowledgeBaseCreate,
    KnowledgeBaseResponse,
)
from scripts.storage.exceptions import EntityNotFoundError

router = APIRouter(tags=["knowledge"])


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
    )


@router.post("/api/documents/{doc_id}/ingest")
def ingest_document(
    doc_id: UUID,
    pipeline: Any = Depends(get_knowledge_pipeline),
) -> dict[str, str]:
    """Trigger document ingestion pipeline."""
    pipeline.ingest(doc_id)
    return {"status": "ingested"}
