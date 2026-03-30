"""Tests for graph template definitions and registry."""

from scripts.core.graph.templates import (
    GraphTemplate,
    TemplateEdgeBlueprint,
    TemplateNodeBlueprint,
    get_template,
    list_templates,
)

VALID_NODE_TYPES = {"entry", "exit", "entry_exit", "processing"}
VALID_EDGE_TYPES = {"unconditional", "conditional"}


class TestListTemplates:
    """Tests for list_templates()."""

    def test_returns_all_templates(self):
        templates = list_templates()
        assert len(templates) == 5

    def test_returns_list_of_graph_template(self):
        templates = list_templates()
        for t in templates:
            assert isinstance(t, GraphTemplate)

    def test_template_ids_are_unique(self):
        templates = list_templates()
        ids = [t.id for t in templates]
        assert len(ids) == len(set(ids))


class TestGetTemplate:
    """Tests for get_template()."""

    def test_returns_template_by_id(self):
        template = get_template("simple-qa")
        assert template is not None
        assert template.id == "simple-qa"
        assert template.name == "Simple Q&A Bot"

    def test_returns_none_for_unknown_id(self):
        assert get_template("nonexistent") is None

    def test_all_registered_templates_retrievable(self):
        for t in list_templates():
            retrieved = get_template(t.id)
            assert retrieved is not None
            assert retrieved.id == t.id


class TestTemplateNodeBlueprints:
    """Validate node blueprints for each template."""

    def test_all_templates_have_nodes(self):
        for t in list_templates():
            assert len(t.node_blueprints) > 0, f"Template '{t.id}' has no nodes"

    def test_node_types_are_valid(self):
        for t in list_templates():
            for node in t.node_blueprints:
                assert node.node_type in VALID_NODE_TYPES, (
                    f"Template '{t.id}', node '{node.name}': "
                    f"invalid type '{node.node_type}'"
                )

    def test_node_names_unique_within_template(self):
        for t in list_templates():
            names = [n.name for n in t.node_blueprints]
            assert len(names) == len(
                set(names)
            ), f"Template '{t.id}' has duplicate node names"

    def test_simple_qa_has_single_entry_exit(self):
        t = get_template("simple-qa")
        assert t is not None
        assert len(t.node_blueprints) == 1
        assert t.node_blueprints[0].node_type == "entry_exit"

    def test_rag_chatbot_has_entry_processing_exit(self):
        t = get_template("rag-chatbot")
        assert t is not None
        types = [n.node_type for n in t.node_blueprints]
        assert types[0] == "entry"
        assert types[-1] == "exit"
        assert types.count("processing") == 2


class TestTemplateEdgeBlueprints:
    """Validate edge blueprints for each template."""

    def test_edge_types_are_valid(self):
        for t in list_templates():
            for edge in t.edge_blueprints:
                assert (
                    edge.edge_type in VALID_EDGE_TYPES
                ), f"Template '{t.id}': invalid edge type '{edge.edge_type}'"

    def test_edge_node_names_exist_in_template(self):
        for t in list_templates():
            node_names = {n.name for n in t.node_blueprints}
            for edge in t.edge_blueprints:
                assert edge.source_node_name in node_names, (
                    f"Template '{t.id}': edge source '{edge.source_node_name}' "
                    f"not in nodes"
                )
                assert edge.target_node_name in node_names, (
                    f"Template '{t.id}': edge target '{edge.target_node_name}' "
                    f"not in nodes"
                )

    def test_conditional_edges_have_conditions(self):
        for t in list_templates():
            for edge in t.edge_blueprints:
                if edge.edge_type == "conditional":
                    assert (
                        edge.condition is not None
                    ), f"Template '{t.id}': conditional edge missing condition"

    def test_simple_qa_has_no_edges(self):
        t = get_template("simple-qa")
        assert t is not None
        assert len(t.edge_blueprints) == 0

    def test_router_agent_has_conditional_edges(self):
        t = get_template("router-agent")
        assert t is not None
        conditional_edges = [
            e for e in t.edge_blueprints if e.edge_type == "conditional"
        ]
        assert len(conditional_edges) == 2


class TestTemplateMetadata:
    """Validate template metadata fields."""

    def test_all_templates_have_required_fields(self):
        for t in list_templates():
            assert t.id, f"Template missing id"
            assert t.name, f"Template '{t.id}' missing name"
            assert t.description, f"Template '{t.id}' missing description"
            assert t.category, f"Template '{t.id}' missing category"
            assert t.setup_guidance, f"Template '{t.id}' missing setup_guidance"
