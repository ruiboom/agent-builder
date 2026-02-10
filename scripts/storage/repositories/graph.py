from scripts.models.graph import Graph
from scripts.storage.repositories.base import BaseRepository


class GraphRepository(BaseRepository):
    """Repository for Graph, Node, and Edge CRUD operations."""

    model = Graph
