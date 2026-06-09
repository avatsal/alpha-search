from typing import Optional
from sqlmodel import SQLModel, Field


class Relationship(SQLModel, table=True):
    """Graph edges connecting any two nodes in the knowledge graph."""
    __tablename__ = "relationships"

    id: Optional[int] = Field(default=None, primary_key=True)
    scenario: str = Field(index=True)
    from_node_id: str
    from_node_type: str    # individual, family, legal_entity
    to_node_id: str
    to_node_type: str      # family, legal_entity, holding, scheme
    edge_type: str         # MEMBER_OF, OWNS, TRUSTEE_OF, BENEFICIARY_OF, KARTA_OF, ASSOCIATED_WITH
    properties: Optional[str] = None  # JSON string for extra metadata
