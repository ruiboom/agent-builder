"""Tests for Graph, Node, and Edge models."""

import uuid

import pytest
from scripts.models.graph import Edge, Graph, Node
from sqlalchemy.exc import IntegrityError


class TestGraphModel:
    """Tests for Graph entity creation and constraints."""

    def test_create_graph_with_required_fields(self, db_session, create_agent):
        """Test 3.1: Create Graph with required fields."""
        agent = create_agent()
        graph = Graph(name="flow", agent_id=agent.id)
        db_session.add(graph)
        db_session.flush()

        assert graph.id is not None
        assert isinstance(graph.id, uuid.UUID)

    def test_graph_requires_valid_agent_id(self, db_session):
        """Test 3.2: Graph requires valid agent_id."""
        graph = Graph(name="orphan", agent_id=uuid.uuid4())
        db_session.add(graph)

        with pytest.raises(IntegrityError):
            db_session.flush()


class TestNodeModel:
    """Tests for Node entity creation and constraints."""

    def test_create_node_with_required_fields(self, db_session, create_graph):
        """Test 3.3: Create Node with required fields."""
        graph = create_graph()
        node = Node(
            graph_id=graph.id,
            name="start",
            node_type="entry",
            configuration={},
        )
        db_session.add(node)
        db_session.flush()

        assert node.id is not None
        assert isinstance(node.id, uuid.UUID)

    def test_node_requires_valid_graph_id(self, db_session):
        """Test 3.4: Node requires valid graph_id."""
        node = Node(
            graph_id=uuid.uuid4(),
            name="orphan",
            node_type="entry",
            configuration={},
        )
        db_session.add(node)

        with pytest.raises(IntegrityError):
            db_session.flush()

    def test_node_configuration_stores_jsonb_data(self, db_session, create_graph):
        """Test 3.5: Node configuration stores JSONB data."""
        graph = create_graph()
        config = {"model": "gpt-4", "temperature": 0.7}
        node = Node(
            graph_id=graph.id,
            name="llm",
            node_type="llm_call",
            configuration=config,
        )
        db_session.add(node)
        db_session.flush()
        db_session.expire(node)

        assert node.configuration == {"model": "gpt-4", "temperature": 0.7}

    def test_node_position_fields_are_optional(self, db_session, create_graph):
        """Test 3.11: Node position fields are optional."""
        graph = create_graph()
        node = Node(
            graph_id=graph.id,
            name="no-pos",
            node_type="entry",
            configuration={},
        )
        db_session.add(node)
        db_session.flush()

        assert node.position_x is None
        assert node.position_y is None


class TestEdgeModel:
    """Tests for Edge entity creation and constraints."""

    def test_create_edge_with_required_fields(
        self, db_session, create_graph, create_node
    ):
        """Test 3.6: Create Edge with required fields."""
        graph = create_graph()
        node1 = create_node(graph_id=graph.id, name="n1")
        node2 = create_node(graph_id=graph.id, name="n2")
        edge = Edge(
            graph_id=graph.id,
            source_node_id=node1.id,
            target_node_id=node2.id,
            edge_type="unconditional",
        )
        db_session.add(edge)
        db_session.flush()

        assert edge.id is not None
        assert isinstance(edge.id, uuid.UUID)

    def test_edge_requires_valid_source_and_target_node_ids(
        self, db_session, create_graph
    ):
        """Test 3.7: Edge requires valid source and target node IDs."""
        graph = create_graph()
        edge = Edge(
            graph_id=graph.id,
            source_node_id=uuid.uuid4(),
            target_node_id=uuid.uuid4(),
            edge_type="unconditional",
        )
        db_session.add(edge)

        with pytest.raises(IntegrityError):
            db_session.flush()

    def test_edge_conditional_type_stores_condition(
        self, db_session, create_graph, create_node
    ):
        """Test 3.8: Edge conditional type stores condition string."""
        graph = create_graph()
        node1 = create_node(graph_id=graph.id, name="n1")
        node2 = create_node(graph_id=graph.id, name="n2")
        edge = Edge(
            graph_id=graph.id,
            source_node_id=node1.id,
            target_node_id=node2.id,
            edge_type="conditional",
            condition="state.intent == 'greeting'",
        )
        db_session.add(edge)
        db_session.flush()
        db_session.expire(edge)

        assert edge.condition == "state.intent == 'greeting'"


class TestGraphRelationships:
    """Tests for Graph relationship navigation."""

    def test_graph_node_one_to_many(self, db_session, create_graph, create_node):
        """Test 3.9: Graph-Node one-to-many relationship."""
        graph = create_graph()
        create_node(graph_id=graph.id, name="n1")
        create_node(graph_id=graph.id, name="n2")
        db_session.expire_all()

        assert len(graph.nodes) == 2

    def test_graph_edge_one_to_many(self, db_session, create_graph, create_node):
        """Test 3.10: Graph-Edge one-to-many relationship."""
        graph = create_graph()
        n1 = create_node(graph_id=graph.id, name="n1")
        n2 = create_node(graph_id=graph.id, name="n2")
        n3 = create_node(graph_id=graph.id, name="n3")

        edge1 = Edge(
            graph_id=graph.id,
            source_node_id=n1.id,
            target_node_id=n2.id,
            edge_type="unconditional",
        )
        edge2 = Edge(
            graph_id=graph.id,
            source_node_id=n2.id,
            target_node_id=n3.id,
            edge_type="unconditional",
        )
        db_session.add_all([edge1, edge2])
        db_session.flush()
        db_session.expire_all()

        assert len(graph.edges) == 2
