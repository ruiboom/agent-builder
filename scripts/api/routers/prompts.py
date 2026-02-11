"""Prompt CRUD + activate + rollback + render endpoints."""

from typing import Any
from uuid import UUID

import jinja2
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from scripts.api.dependencies import get_prompt_repo, get_prompt_service
from scripts.api.schemas.prompts import (
    PromptCreate,
    PromptListResponse,
    PromptRenderRequest,
    PromptRenderResponse,
    PromptResponse,
    PromptRollbackRequest,
)
from scripts.storage.exceptions import EntityNotFoundError

router = APIRouter(prefix="/api/prompts", tags=["prompts"])


@router.get("", response_model=PromptListResponse)
def list_prompts(
    agent_id: UUID,
    repo: Any = Depends(get_prompt_repo),
) -> dict[str, Any]:
    """List prompts filtered by agent_id."""
    prompts = repo.list_by_agent_id(agent_id)
    return {"items": prompts, "total": len(prompts)}


@router.post("", status_code=201, response_model=PromptResponse)
def create_prompt(
    body: PromptCreate,
    service: Any = Depends(get_prompt_service),
) -> Any:
    """Create a new prompt version."""
    return service.create_version(
        agent_id=body.agent_id,
        name=body.name,
        content=body.content,
        variables=body.variables,
    )


@router.get("/{prompt_id}", response_model=PromptResponse)
def get_prompt(
    prompt_id: UUID,
    repo: Any = Depends(get_prompt_repo),
) -> Any:
    """Get a prompt by ID."""
    prompt = repo.get_by_id(prompt_id)
    if prompt is None:
        raise EntityNotFoundError(f"Prompt {prompt_id} not found")
    return prompt


@router.post("/{prompt_id}/activate", response_model=PromptResponse)
def activate_prompt(
    prompt_id: UUID,
    service: Any = Depends(get_prompt_service),
) -> Any:
    """Activate a prompt version."""
    return service.activate(prompt_id)


@router.post("/rollback", response_model=PromptResponse)
def rollback_prompt(
    body: PromptRollbackRequest,
    service: Any = Depends(get_prompt_service),
) -> Any:
    """Rollback to a specific prompt version."""
    return service.rollback(
        agent_id=body.agent_id,
        name=body.name,
        version=body.version,
    )


@router.post("/{prompt_id}/render", response_model=PromptRenderResponse)
def render_prompt(
    prompt_id: UUID,
    body: PromptRenderRequest,
    service: Any = Depends(get_prompt_service),
) -> Any:
    """Render a prompt template with variables."""
    try:
        rendered = service.render(prompt_id, body.variables)
    except jinja2.UndefinedError as exc:
        return JSONResponse(
            status_code=422,
            content={"detail": str(exc)},
        )
    return {"rendered": rendered}
