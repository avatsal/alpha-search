"""
Audit log router — exposes AI audit trail and aggregate stats.
"""
import json
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlmodel import Session, select, func

from app.db.session import get_session
from app.models.audit import AuditLog

router = APIRouter()


@router.get("")
def get_audit_log(
    scenario: Optional[str] = Query(default=None),
    limit: int = Query(default=50, le=200),
    session_id: Optional[str] = Query(default=None),
    session: Session = Depends(get_session),
):
    stmt = select(AuditLog).order_by(AuditLog.created_at.desc())  # type: ignore[arg-type]
    if scenario:
        stmt = stmt.where(AuditLog.scenario == scenario)
    if session_id:
        stmt = stmt.where(AuditLog.session_id == session_id)
    stmt = stmt.limit(limit)
    records = session.exec(stmt).all()
    return [
        {
            "id": r.id,
            "created_at": r.created_at,
            "scenario": r.scenario,
            "session_id": r.session_id,
            "message_role": r.message_role,
            "content_preview": (r.content or "")[:80],
            "tool_name": r.tool_name,
            "grounding_score": r.grounding_score,
            "tokens_used": r.tokens_used,
        }
        for r in records
    ]


@router.get("/stats")
def get_audit_stats(session: Session = Depends(get_session)):
    all_records = session.exec(select(AuditLog)).all()

    total_interactions = len(all_records)
    assistant_msgs = [r for r in all_records if r.message_role == "assistant"]
    scored = [r for r in assistant_msgs if r.grounding_score is not None]
    avg_grounding = sum(r.grounding_score for r in scored) / len(scored) if scored else 0.0  # type: ignore[arg-type]

    tool_calls = len([r for r in all_records if r.message_role == "tool"])

    # Count governed refusals — stored with tool_name = "governed_refusal"
    governed_refusals = len([r for r in all_records if r.tool_name == "governed_refusal"])

    # Sessions today
    today = datetime.now(tz=timezone.utc).date().isoformat()
    session_ids_today: set[str] = {
        r.session_id for r in all_records if r.created_at.startswith(today)
    }
    sessions_today = len(session_ids_today)

    return {
        "total_interactions": total_interactions,
        "avg_grounding_score": round(avg_grounding, 4),
        "grounding_rate_display": f"{avg_grounding * 100:.1f}%",
        "tool_calls": tool_calls,
        "governed_refusals": governed_refusals,
        "sessions_today": sessions_today,
    }
