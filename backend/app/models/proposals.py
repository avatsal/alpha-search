"""
Models for agent events, suitability checks, and proposals (Phase C).
"""
from typing import Optional
from sqlmodel import SQLModel, Field


class AgentEvent(SQLModel, table=True):
    __tablename__ = "agent_events"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: str  # ISO datetime
    scenario: str = Field(index=True)
    agent_name: str  # "Advisory Agent" | "Operations Agent" | "Compliance Agent" | "Insights Agent" | "Onboarding Agent"
    event_type: str  # "detection" | "proposal_drafted" | "reconciliation" | "alert" | "approval_pending"
    title: str  # short headline
    description: str  # one-sentence detail
    severity: str = "info"  # "info" | "warning" | "critical"
    family_id: Optional[str] = None  # if family-specific
    family_name: Optional[str] = None
    proposal_id: Optional[int] = None  # FK to Proposal if related


class SuitabilityCheck(SQLModel, table=True):
    __tablename__ = "suitability_checks"

    id: Optional[int] = Field(default=None, primary_key=True)
    proposal_id: int = Field(index=True)
    check_name: str  # "Risk Profile Match" | "Concentration Limit" | "Whitelist Check" | "Minimum Holding Period"
    passed: bool
    detail: str  # explanation


class Proposal(SQLModel, table=True):
    __tablename__ = "proposals"

    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: str
    scenario: str = Field(index=True)
    family_id: str
    family_name: str
    agent_name: str = "Advisory Agent"
    proposal_type: str  # "rebalance" | "switch" | "sip_step_up" | "redemption"
    title: str
    rationale: str
    evidence: str  # JSON: list of evidence items with source refs
    before_allocation: str  # JSON: {equity: 65, debt: 20, hybrid: 15}
    after_allocation: str   # JSON
    estimated_impact: str   # e.g. "Reduce equity drift from 72% to 65%, align with Moderate profile"
    suitability_passed: bool = False
    suitability_score: str = "0/4"  # e.g. "4/4"
    status: str = "pending"  # "pending" | "approved" | "rejected" | "executed"
    approved_by: Optional[str] = None
    approved_at: Optional[str] = None
    client_message_preview: Optional[str] = None  # WhatsApp preview text (only set after approval)
