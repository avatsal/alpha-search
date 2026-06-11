"""
Knowledge graph node and edge registry models.
"""
from typing import Optional
from sqlmodel import SQLModel, Field


class GraphNode(SQLModel, table=True):
    """Unified node registry for the knowledge graph."""
    __tablename__ = "graph_nodes"

    id: str = Field(primary_key=True)   # same as entity id
    scenario: str = Field(index=True)
    family_id: str = Field(index=True)
    node_type: str  # "individual"|"legal_entity"|"family"|"holding"|"equity"|"pms"|"aif"|"fd"|"insurance"|"goal"
    label: str      # display name
    properties: str = "{}"  # JSON: extra metadata for viz tooltip


class GraphEdge(SQLModel, table=True):
    __tablename__ = "graph_edges"

    id: Optional[int] = Field(default=None, primary_key=True)
    scenario: str = Field(index=True)
    family_id: str = Field(index=True)
    source_id: str   # GraphNode id
    target_id: str   # GraphNode id
    edge_type: str   # "owns"|"member_of"|"trustee_of"|"beneficiary_of"|"nominee_of"|"poa_holder"|"has_goal"
    weight: float = 1.0  # for viz sizing
