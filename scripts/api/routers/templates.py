"""Graph template endpoints."""

from fastapi import APIRouter

from scripts.api.schemas.templates import (
    TemplateDetailResponse,
    TemplateEdgeBlueprintResponse,
    TemplateMetadataResponse,
    TemplateNodeBlueprintResponse,
)
from scripts.core.graph.templates import get_template, list_templates
from scripts.storage.exceptions import EntityNotFoundError

router = APIRouter(prefix="/api/templates", tags=["templates"])


@router.get("", response_model=list[TemplateMetadataResponse])
def list_all_templates() -> list[TemplateMetadataResponse]:
    """List all available graph templates (metadata only)."""
    return [
        TemplateMetadataResponse(
            id=t.id,
            name=t.name,
            description=t.description,
            category=t.category,
        )
        for t in list_templates()
    ]


@router.get("/{template_id}", response_model=TemplateDetailResponse)
def get_template_detail(template_id: str) -> TemplateDetailResponse:
    """Get full detail for a single template."""
    t = get_template(template_id)
    if t is None:
        raise EntityNotFoundError(f"Template '{template_id}' not found")
    return TemplateDetailResponse(
        id=t.id,
        name=t.name,
        description=t.description,
        category=t.category,
        setup_guidance=t.setup_guidance,
        nodes=[
            TemplateNodeBlueprintResponse(
                name=n.name,
                node_type=n.node_type,
                position_x=n.position_x,
                position_y=n.position_y,
                configuration=n.configuration,
            )
            for n in t.node_blueprints
        ],
        edges=[
            TemplateEdgeBlueprintResponse(
                source_node_name=e.source_node_name,
                target_node_name=e.target_node_name,
                edge_type=e.edge_type,
                condition=e.condition,
            )
            for e in t.edge_blueprints
        ],
    )
