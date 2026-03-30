"""Hard-coded graph templates for common agent patterns."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class TemplateNodeBlueprint:
    """Blueprint for a node within a graph template."""

    name: str
    node_type: str
    position_x: float
    position_y: float
    configuration: dict[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class TemplateEdgeBlueprint:
    """Blueprint for an edge within a graph template."""

    source_node_name: str
    target_node_name: str
    edge_type: str = "unconditional"
    condition: str | None = None


@dataclass(frozen=True)
class GraphTemplate:
    """A preset graph structure that can be applied to an agent's graph."""

    id: str
    name: str
    description: str
    category: str
    setup_guidance: str
    node_blueprints: list[TemplateNodeBlueprint]
    edge_blueprints: list[TemplateEdgeBlueprint]


# ---------------------------------------------------------------------------
# Template registry
# ---------------------------------------------------------------------------

TEMPLATES: dict[str, GraphTemplate] = {}


def _register(template: GraphTemplate) -> None:
    TEMPLATES[template.id] = template


_register(
    GraphTemplate(
        id="simple-qa",
        name="Simple Q&A Bot",
        description=(
            "Simplest possible agent — one node handles both entry and exit. "
            "Perfect for basic question-answering without multi-step logic."
        ),
        category="basic",
        setup_guidance=(
            "Configure the node with a prompt that instructs the LLM to answer "
            "user questions directly."
        ),
        node_blueprints=[
            TemplateNodeBlueprint(
                name="Q&A",
                node_type="entry_exit",
                position_x=400.0,
                position_y=200.0,
            ),
        ],
        edge_blueprints=[],
    )
)

_register(
    GraphTemplate(
        id="rag-chatbot",
        name="RAG Chatbot",
        description=(
            "Retrieval-augmented generation pattern. Queries a knowledge base "
            "for relevant context, then generates a grounded response."
        ),
        category="retrieval",
        setup_guidance=(
            "1. Upload documents to a knowledge base in the Knowledge tab.\n"
            "2. Configure the Knowledge Retrieval node with a knowledge_base_id "
            "in its configuration.\n"
            "3. Configure the Response Generation node with a prompt that uses "
            "the retrieved context to answer the user's question."
        ),
        node_blueprints=[
            TemplateNodeBlueprint(
                name="Entry",
                node_type="entry",
                position_x=100.0,
                position_y=200.0,
            ),
            TemplateNodeBlueprint(
                name="Knowledge Retrieval",
                node_type="processing",
                position_x=350.0,
                position_y=200.0,
            ),
            TemplateNodeBlueprint(
                name="Response Generation",
                node_type="processing",
                position_x=600.0,
                position_y=200.0,
            ),
            TemplateNodeBlueprint(
                name="Exit",
                node_type="exit",
                position_x=850.0,
                position_y=200.0,
            ),
        ],
        edge_blueprints=[
            TemplateEdgeBlueprint(
                source_node_name="Entry",
                target_node_name="Knowledge Retrieval",
            ),
            TemplateEdgeBlueprint(
                source_node_name="Knowledge Retrieval",
                target_node_name="Response Generation",
            ),
            TemplateEdgeBlueprint(
                source_node_name="Response Generation",
                target_node_name="Exit",
            ),
        ],
    )
)

_register(
    GraphTemplate(
        id="multi-step-pipeline",
        name="Multi-Step Pipeline",
        description=(
            "Generic sequential processing pipeline with three stages. "
            "Useful for workflows with distinct processing steps."
        ),
        category="pipeline",
        setup_guidance=(
            "Configure each processing node with a prompt for its stage:\n"
            "- Step 1: Initial processing (e.g. extract key info)\n"
            "- Step 2: Transform or enrich (e.g. rewrite, summarise)\n"
            "- Step 3: Final output (e.g. format response)"
        ),
        node_blueprints=[
            TemplateNodeBlueprint(
                name="Entry",
                node_type="entry",
                position_x=100.0,
                position_y=200.0,
            ),
            TemplateNodeBlueprint(
                name="Step 1",
                node_type="processing",
                position_x=300.0,
                position_y=200.0,
            ),
            TemplateNodeBlueprint(
                name="Step 2",
                node_type="processing",
                position_x=500.0,
                position_y=200.0,
            ),
            TemplateNodeBlueprint(
                name="Step 3",
                node_type="processing",
                position_x=700.0,
                position_y=200.0,
            ),
            TemplateNodeBlueprint(
                name="Exit",
                node_type="exit",
                position_x=900.0,
                position_y=200.0,
            ),
        ],
        edge_blueprints=[
            TemplateEdgeBlueprint(
                source_node_name="Entry",
                target_node_name="Step 1",
            ),
            TemplateEdgeBlueprint(
                source_node_name="Step 1",
                target_node_name="Step 2",
            ),
            TemplateEdgeBlueprint(
                source_node_name="Step 2",
                target_node_name="Step 3",
            ),
            TemplateEdgeBlueprint(
                source_node_name="Step 3",
                target_node_name="Exit",
            ),
        ],
    )
)

_register(
    GraphTemplate(
        id="router-agent",
        name="Router Agent",
        description=(
            "Conditional routing pattern. A router node analyses the input "
            "and directs it to one of two specialised handler nodes."
        ),
        category="routing",
        setup_guidance=(
            "1. Configure the Router node with a prompt that outputs a routing "
            "decision (e.g. the word 'A' or 'B').\n"
            "2. Configure Handler A and Handler B with prompts for each route.\n"
            "3. The conditional edges use the conditions shown — adjust them "
            "to match your router's output format."
        ),
        node_blueprints=[
            TemplateNodeBlueprint(
                name="Entry",
                node_type="entry",
                position_x=100.0,
                position_y=200.0,
            ),
            TemplateNodeBlueprint(
                name="Router",
                node_type="processing",
                position_x=350.0,
                position_y=200.0,
            ),
            TemplateNodeBlueprint(
                name="Handler A",
                node_type="processing",
                position_x=600.0,
                position_y=80.0,
            ),
            TemplateNodeBlueprint(
                name="Handler B",
                node_type="processing",
                position_x=600.0,
                position_y=320.0,
            ),
            TemplateNodeBlueprint(
                name="Exit",
                node_type="exit",
                position_x=850.0,
                position_y=200.0,
            ),
        ],
        edge_blueprints=[
            TemplateEdgeBlueprint(
                source_node_name="Entry",
                target_node_name="Router",
            ),
            TemplateEdgeBlueprint(
                source_node_name="Router",
                target_node_name="Handler A",
                edge_type="conditional",
                condition="route == 'A'",
            ),
            TemplateEdgeBlueprint(
                source_node_name="Router",
                target_node_name="Handler B",
                edge_type="conditional",
                condition="route == 'B'",
            ),
            TemplateEdgeBlueprint(
                source_node_name="Handler A",
                target_node_name="Exit",
            ),
            TemplateEdgeBlueprint(
                source_node_name="Handler B",
                target_node_name="Exit",
            ),
        ],
    )
)

_register(
    GraphTemplate(
        id="relevance-brain-rewriter",
        name="Relevance Classifier + Brain + Rewriter",
        description=(
            "Preprocessing feeds into an exception classifier that splits "
            "messages into two paths: exceptions get a canned response, while "
            "normal queries flow through a Brain node for deep processing, "
            "then a Rewriter node for polished output."
        ),
        category="routing",
        setup_guidance=(
            "1. Configure the Preprocessing node to normalise or enrich the "
            "incoming message before classification.\n"
            "2. Configure the Exception Classifier with a prompt that routes "
            "input as 'exception' or 'normal'.\n"
            "3. Configure the Canned Response node with a polite fallback "
            "message for exception cases.\n"
            "4. Configure the Brain node with your core reasoning prompt.\n"
            "5. Configure the Rewriter node to refine and format the Brain's "
            "output before returning to the user."
        ),
        node_blueprints=[
            TemplateNodeBlueprint(
                name="Preprocessing",
                node_type="entry",
                position_x=500.0,
                position_y=50.0,
            ),
            TemplateNodeBlueprint(
                name="Exception Classifier",
                node_type="processing",
                position_x=500.0,
                position_y=200.0,
            ),
            TemplateNodeBlueprint(
                name="Canned Response",
                node_type="exit",
                position_x=200.0,
                position_y=200.0,
            ),
            TemplateNodeBlueprint(
                name="Brain",
                node_type="processing",
                position_x=500.0,
                position_y=400.0,
            ),
            TemplateNodeBlueprint(
                name="Rewriter",
                node_type="exit",
                position_x=500.0,
                position_y=600.0,
            ),
        ],
        edge_blueprints=[
            TemplateEdgeBlueprint(
                source_node_name="Preprocessing",
                target_node_name="Exception Classifier",
            ),
            TemplateEdgeBlueprint(
                source_node_name="Exception Classifier",
                target_node_name="Canned Response",
                edge_type="conditional",
                condition="route == 'exception'",
            ),
            TemplateEdgeBlueprint(
                source_node_name="Exception Classifier",
                target_node_name="Brain",
                edge_type="conditional",
                condition="route == 'normal'",
            ),
            TemplateEdgeBlueprint(
                source_node_name="Brain",
                target_node_name="Rewriter",
            ),
        ],
    )
)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def list_templates() -> list[GraphTemplate]:
    """Return all available graph templates."""
    return list(TEMPLATES.values())


def get_template(template_id: str) -> GraphTemplate | None:
    """Return a template by ID, or None if not found."""
    return TEMPLATES.get(template_id)
