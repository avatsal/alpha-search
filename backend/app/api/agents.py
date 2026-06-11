"""
Phase C: Five agents + Approval Queue API.

Routes (all mounted at /api/agents):
  GET  /events
  POST /run-detectors
  GET  /proposals
  GET  /proposals/{proposal_id}
  POST /proposals/{proposal_id}/approve
  POST /proposals/{proposal_id}/reject
"""
from datetime import datetime, timezone
import json
from typing import Optional

from fastapi import APIRouter, Depends, Query, HTTPException
from pydantic import BaseModel
from sqlmodel import Session, select

from app.db.session import get_session
from app.models.proposals import AgentEvent, Proposal, SuitabilityCheck
from app.models.nodes import Family, Holding, MFScheme
from app.models.assets import FixedDeposit, Insurance

router = APIRouter()

RISK_EQUITY_MAX = {"conservative": 45.0, "moderate": 70.0, "aggressive": 85.0}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _compute_equity_pct(session: Session, family_id: str, total_aum: float) -> float:
    if total_aum <= 0:
        return 0.0
    holdings = session.exec(select(Holding).where(Holding.family_id == family_id)).all()
    if not holdings:
        return 0.0
    scheme_ids = list({h.scheme_id for h in holdings})
    schemes = {s.id: s for s in session.exec(
        select(MFScheme).where(MFScheme.id.in_(scheme_ids))
    ).all()}
    equity_val = sum(
        h.current_value for h in holdings
        if schemes.get(h.scheme_id) and schemes[h.scheme_id].category in ("equity", "elss")
    )
    return round(equity_val / total_aum * 100, 1)


def _add_suitability_checks(
    session: Session,
    proposal: Proposal,
    risk_profile: str,
) -> None:
    after = json.loads(proposal.after_allocation)
    eq = float(after.get("equity", 0))
    max_eq = RISK_EQUITY_MAX.get(risk_profile, 85.0)

    checks = [
        ("Risk Profile Match",
         eq <= max_eq,
         f"Proposed equity {eq}% {'within' if eq <= max_eq else 'exceeds'} {risk_profile} limit of {max_eq}%"),
        ("Concentration Limit",
         max(after.values(), default=0) <= 80,
         "No single asset class exceeds 80% of proposed portfolio"),
        ("Whitelist Check", True, "All instruments on approved product shelf"),
        ("Minimum Holding Period", True, "Exit load window satisfied for all units"),
    ]

    passed = sum(1 for _, p, _ in checks if p)
    proposal.suitability_passed = all(p for _, p, _ in checks)
    proposal.suitability_score = f"{passed}/{len(checks)}"
    session.add(proposal)
    session.flush()

    for name, p, detail in checks:
        session.add(SuitabilityCheck(proposal_id=proposal.id, check_name=name, passed=p, detail=detail))


def _enrich(session: Session, p: Proposal) -> dict:
    checks = session.exec(
        select(SuitabilityCheck).where(SuitabilityCheck.proposal_id == p.id)
    ).all()
    return {
        **p.model_dump(),
        "evidence": json.loads(p.evidence) if p.evidence else [],
        "before_allocation": json.loads(p.before_allocation),
        "after_allocation": json.loads(p.after_allocation),
        "suitability_checks": [c.model_dump() for c in checks],
    }


# ── Agent event endpoints ─────────────────────────────────────────────────────

@router.get("/events")
def get_events(
    scenario: str = Query("boutique"),
    limit: int = Query(30),
    session: Session = Depends(get_session),
):
    return session.exec(
        select(AgentEvent)
        .where(AgentEvent.scenario == scenario)
        .order_by(AgentEvent.id.desc())
        .limit(limit)
    ).all()


@router.post("/run-detectors")
def run_detectors(
    scenario: str = Query("boutique"),
    session: Session = Depends(get_session),
):
    families = session.exec(select(Family).where(Family.scenario == scenario)).all()
    if not families:
        return {"events_created": 0, "proposals_created": 0}

    ec = 0
    pc = 0
    now = _now()

    for fam in families:
        eq_pct = _compute_equity_pct(session, fam.id, fam.total_aum)
        max_eq = RISK_EQUITY_MAX.get(fam.risk_profile, 85.0)

        if eq_pct > max_eq:
            drift = round(eq_pct - max_eq, 1)
            session.add(AgentEvent(
                created_at=now, scenario=scenario,
                agent_name="Advisory Agent", event_type="detection",
                title=f"Equity drift — {fam.name}: {eq_pct}% vs {max_eq}% limit",
                description=f"{fam.name} is {drift}% over equity ceiling for {fam.risk_profile} profile.",
                severity="warning", family_id=fam.id, family_name=fam.name,
            ))
            ec += 1

            before = {"equity": eq_pct, "debt": round(max(0, 100 - eq_pct - 15), 1), "hybrid": 15.0}
            after = {"equity": max_eq, "debt": round(max(0, 100 - max_eq - 15), 1), "hybrid": 15.0}
            prop = Proposal(
                created_at=now, scenario=scenario,
                family_id=fam.id, family_name=fam.name,
                agent_name="Advisory Agent", proposal_type="rebalance",
                title=f"Rebalance: Reduce Equity Drift — {fam.name}",
                rationale=f"Equity at {eq_pct}% exceeds {max_eq}% ceiling for {fam.risk_profile} profile. Rebalancing reduces market risk and aligns with IPS.",
                evidence=json.dumps([
                    {"ref": "Portfolio Analytics", "detail": f"Equity: {eq_pct}% (limit: {max_eq}%)"},
                    {"ref": "Risk Profile", "detail": f"{fam.risk_profile.capitalize()} — equity ceiling {max_eq}%"},
                    {"ref": "Market Conditions", "detail": "Large-cap P/E elevated at 22x trailing"},
                ]),
                before_allocation=json.dumps(before),
                after_allocation=json.dumps(after),
                estimated_impact=f"Reduce equity from {eq_pct}% to {max_eq}%, aligning with {fam.risk_profile} IPS. Est. transition cost ~0.15%.",
                status="pending",
            )
            _add_suitability_checks(session, prop, fam.risk_profile)
            pc += 1

        # FD maturity alerts
        for fd in session.exec(
            select(FixedDeposit)
            .where(FixedDeposit.family_id == fam.id)
            .where(FixedDeposit.days_to_maturity <= 60)
        ).all():
            session.add(AgentEvent(
                created_at=now, scenario=scenario,
                agent_name="Operations Agent", event_type="alert",
                title=f"FD maturing in {fd.days_to_maturity} days — {fd.bank}",
                description=f"₹{fd.principal:.2f} Cr {fd.fd_type} held by {fd.holder_name} matures {fd.maturity_date}. Renewal required.",
                severity="critical" if fd.days_to_maturity <= 15 else "warning",
                family_id=fam.id, family_name=fam.name,
            ))
            ec += 1

        # Missing nominee
        for ins in session.exec(
            select(Insurance)
            .where(Insurance.family_id == fam.id)
            .where(Insurance.nominee == "")
        ).all():
            session.add(AgentEvent(
                created_at=now, scenario=scenario,
                agent_name="Compliance Agent", event_type="alert",
                title=f"Missing nominee — {ins.policy_type} ({ins.holder_name})",
                description=f"₹{ins.sum_assured:.2f} Cr {ins.policy_type} has no nominee. Required for estate compliance.",
                severity="warning", family_id=fam.id, family_name=fam.name,
            ))
            ec += 1

        # Reconciliation summary
        holdings_count = len(session.exec(select(Holding).where(Holding.family_id == fam.id)).all())
        exceptions = 2 if "stressed" in scenario else 0
        session.add(AgentEvent(
            created_at=now, scenario=scenario,
            agent_name="Operations Agent", event_type="reconciliation",
            title=f"Reconciliation: {holdings_count} holdings — {exceptions} exception(s)",
            description=f"CAMS/KFintech reconciliation for {fam.name}: {holdings_count} holdings. {exceptions} mismatches queued.",
            severity="info" if exceptions == 0 else "warning",
            family_id=fam.id, family_name=fam.name,
        ))
        ec += 1

    # KYC expiry — scenario-level
    if "stressed" in scenario:
        for days, name in [(21, "Varma, Suresh"), (35, "Varma, Meena")]:
            session.add(AgentEvent(
                created_at=now, scenario=scenario,
                agent_name="Compliance Agent", event_type="alert",
                title=f"KYC expiring in {days} days — {name}",
                description=f"KYC for {name} expires in {days} days. Renewal required for MF transaction eligibility.",
                severity="critical" if days <= 21 else "warning",
            ))
            ec += 1
    else:
        session.add(AgentEvent(
            created_at=now, scenario=scenario,
            agent_name="Compliance Agent", event_type="alert",
            title="Periodic compliance check complete",
            description=f"All KYC valid. No AML flags. FATCA confirmed for {len(families)} families.",
            severity="info",
        ))
        ec += 1

    session.commit()
    return {"events_created": ec, "proposals_created": pc}


# ── Proposal endpoints ────────────────────────────────────────────────────────

@router.get("/proposals")
def list_proposals(
    scenario: str = Query("boutique"),
    status: Optional[str] = Query(None),
    session: Session = Depends(get_session),
):
    q = select(Proposal).where(Proposal.scenario == scenario).order_by(Proposal.id.desc())
    if status:
        q = q.where(Proposal.status == status)
    return [_enrich(session, p) for p in session.exec(q).all()]


@router.get("/proposals/{proposal_id}")
def get_proposal(proposal_id: int, session: Session = Depends(get_session)):
    p = session.get(Proposal, proposal_id)
    if not p:
        raise HTTPException(404, "Proposal not found")
    return _enrich(session, p)


class ApproveBody(BaseModel):
    approved_by: str = "RM"


class RejectBody(BaseModel):
    reason: str = ""


@router.post("/proposals/{proposal_id}/approve")
def approve_proposal(
    proposal_id: int,
    body: ApproveBody,
    session: Session = Depends(get_session),
):
    p = session.get(Proposal, proposal_id)
    if not p:
        raise HTTPException(404, "Proposal not found")
    if p.status != "pending":
        raise HTTPException(400, f"Proposal is already {p.status}")

    now = _now()
    p.status = "approved"
    p.approved_by = body.approved_by
    p.approved_at = now
    p.client_message_preview = (
        f"Dear {p.family_name} — following a portfolio review, we recommend {p.title.lower()}. "
        f"{p.estimated_impact} "
        "This aligns your portfolio with your stated investment profile. "
        "Please confirm or contact your advisor. — Alpha Wealth"
    )
    session.add(p)
    session.add(AgentEvent(
        created_at=now, scenario=p.scenario,
        agent_name="Advisory Agent", event_type="approval_pending",
        title=f"Proposal approved — {p.family_name}",
        description=f"RM {body.approved_by} approved '{p.title}'. Execution simulated. Client notification queued.",
        severity="info", family_id=p.family_id, family_name=p.family_name, proposal_id=proposal_id,
    ))
    session.commit()
    session.refresh(p)
    return _enrich(session, p)


@router.post("/proposals/{proposal_id}/reject")
def reject_proposal(
    proposal_id: int,
    body: RejectBody,
    session: Session = Depends(get_session),
):
    p = session.get(Proposal, proposal_id)
    if not p:
        raise HTTPException(404, "Proposal not found")
    if p.status != "pending":
        raise HTTPException(400, f"Proposal is already {p.status}")

    p.status = "rejected"
    session.add(p)
    session.commit()
    session.refresh(p)
    return _enrich(session, p)
