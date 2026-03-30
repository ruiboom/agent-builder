"""Template Pydantic schemas."""

from pydantic import BaseModel, Field


class TemplateNodeBlueprintResponse(BaseModel):
    """Response schema for a template node blueprint."""

    name: str
    node_type: str
    position_x: float
    position_y: float
    configuration: dict[str, object] = Field(default_factory=dict)


class TemplateEdgeBlueprintResponse(BaseModel):
    """Response schema for a template edge blueprint."""

    source_node_name: str
    target_node_name: str
    edge_type: str
    condition: str | None = None


class TemplateMetadataResponse(BaseModel):
    """Response schema for template metadata (list view)."""

    id: str
    name: str
    description: str
    category: str


class TemplateDetailResponse(TemplateMetadataResponse):
    """Response schema for full template detail."""

    setup_guidance: str
    nodes: list[TemplateNodeBlueprintResponse]
    edges: list[TemplateEdgeBlueprintResponse]


class ApplyTemplateRequest(BaseModel):
    """Request schema for applying a template to a graph."""

    template_id: str = Field(..., min_length=1)


class ApplyTemplateResponse(BaseModel):
    """Response schema after applying a template."""

    status: str
    node_count: int
    edge_count: int
