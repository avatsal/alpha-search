"""
Audit models for AI traceability — AuditLog and CalcAudit.
"""
from typing import Optional
from sqlmodel import SQLModel, Field


class AuditLog(SQLModel, table=True):
    __tablename__ = "ai_audit_log"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: str          # ISO datetime string
    scenario: str
    session_id: str          # UUID passed from frontend
    message_role: str        # "user" | "assistant" | "tool"
    content: str             # full text or JSON
    tool_name: Optional[str] = None
    sources_json: Optional[str] = None   # JSON array of source refs
    grounding_score: Optional[float] = None  # 0.0–1.0, only on assistant messages
    tokens_used: Optional[int] = None


class CalcAudit(SQLModel, table=True):
    __tablename__ = "calc_audit"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: str
    scenario: str
    calc_type: str   # "xirr" | "weighted_xirr" | "allocation_pct" | "revenue"
    entity_id: str   # holding_id or family_id
    inputs_json: str  # cashflows or input values as JSON
    output: float
    method: str      # e.g. "weighted_avg_xirr"
