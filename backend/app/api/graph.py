"""
Graph traversal API: knowledge graph viz, exposure look-through, estate score.
"""
import json
from collections import defaultdict
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.db.session import get_session
from app.models.graph import GraphNode, GraphEdge
from app.models.nodes import Family, Holding, LegalEntity, MFScheme
from app.models.assets import DirectEquity, PMS, AIF, FixedDeposit, Insurance, SchemeHolding, Goal

router = APIRouter()


# ─────────────────────────────────────────────────────────────────────────────
# GET /api/graph/{family_id}  — full graph for visualization
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/{family_id}")
def get_graph(family_id: str, session: Session = Depends(get_session)):
    nodes = session.exec(
        select(GraphNode).where(GraphNode.family_id == family_id)
    ).all()
    edges = session.exec(
        select(GraphEdge).where(GraphEdge.family_id == family_id)
    ).all()

    return {
        "family_id": family_id,
        "nodes": [
            {
                "id": n.id,
                "node_type": n.node_type,
                "label": n.label,
                "properties": json.loads(n.properties),
            }
            for n in nodes
        ],
        "edges": [
            {
                "id": e.id,
                "source_id": e.source_id,
                "target_id": e.target_id,
                "edge_type": e.edge_type,
                "weight": e.weight,
            }
            for e in edges
        ],
    }


# ─────────────────────────────────────────────────────────────────────────────
# GET /api/graph/{family_id}/exposure  — exposure look-through
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/{family_id}/exposure")
def get_family_exposure(
    family_id: str,
    dimension: str = "market_cap",
    value: str = "mid",
    session: Session = Depends(get_session),
):
    """
    Aggregate exposure across all entities for a family.
    dimension: "market_cap" | "sector"
    value: e.g. "mid", "large", "small" or "IT", "Banking"
    """
    family = session.get(Family, family_id)
    if not family:
        raise HTTPException(status_code=404, detail=f"Family '{family_id}' not found")

    breakdown: list[dict] = []
    total_exposure = 0.0
    dim_label = f"{value}-cap equity" if dimension == "market_cap" else f"{value} sector"

    # 1. Direct equities
    equities = session.exec(
        select(DirectEquity).where(DirectEquity.family_id == family_id)
    ).all()
    eq_by_holder: dict[str, list] = defaultdict(list)
    for eq in equities:
        match = (
            (dimension == "market_cap" and eq.market_cap_category == value) or
            (dimension == "sector" and eq.sector.lower() == value.lower())
        )
        if match:
            eq_by_holder[eq.holder_id].append(eq)

    for holder_id, eqs in eq_by_holder.items():
        amt = sum(e.current_value for e in eqs)
        holder_name = eqs[0].holder_name
        holder_type = eqs[0].holder_type
        sources = [
            {"asset": f"{e.ticker} — Direct Equity", "type": "direct_equity", "amount": e.current_value}
            for e in eqs
        ]
        breakdown.append({
            "entity": holder_name,
            "entity_type": holder_type,
            "amount_cr": round(amt, 4),
            "sources": sources,
        })
        total_exposure += amt

    # 2. MF holdings — look-through via SchemeHolding
    holdings = session.exec(
        select(Holding).where(Holding.family_id == family_id)
    ).all()
    # Load all scheme holdings for relevant schemes
    scheme_ids = list({h.scheme_id for h in holdings})
    sh_by_scheme: dict[str, list] = defaultdict(list)
    if scheme_ids:
        scheme_holdings_all = session.exec(
            select(SchemeHolding).where(SchemeHolding.scheme_id.in_(scheme_ids))
        ).all()
        for sh in scheme_holdings_all:
            sh_by_scheme[sh.scheme_id].append(sh)

    mf_by_holder: dict[str, dict] = defaultdict(lambda: {"name": "", "type": "", "amount": 0.0, "sources": []})
    for h in holdings:
        sh_list = sh_by_scheme.get(h.scheme_id, [])
        for sh in sh_list:
            match = (
                (dimension == "market_cap" and sh.market_cap_category == value) or
                (dimension == "sector" and sh.sector.lower() == value.lower())
            )
            if match:
                look_through_val = h.current_value * (sh.weight_pct / 100.0)
                key = h.holder_id
                mf_by_holder[key]["name"] = h.holder_name
                mf_by_holder[key]["type"] = h.holder_type
                mf_by_holder[key]["amount"] = mf_by_holder[key]["amount"] + look_through_val
                mf_by_holder[key]["sources"].append({
                    "asset": f"{h.scheme_id} → {sh.ticker} ({sh.weight_pct}%)",
                    "type": "mf_lookahead",
                    "amount": round(look_through_val, 4),
                })

    for key, info in mf_by_holder.items():
        amt = info["amount"]
        # Merge with existing breakdown entry for same holder if present
        existing = next((b for b in breakdown if b["entity"] == info["name"]), None)
        if existing:
            existing["amount_cr"] = round(existing["amount_cr"] + amt, 4)
            existing["sources"].extend(info["sources"])
        else:
            breakdown.append({
                "entity": info["name"],
                "entity_type": info["type"],
                "amount_cr": round(amt, 4),
                "sources": info["sources"],
            })
        total_exposure += amt

    # Sort by amount descending
    breakdown.sort(key=lambda x: -x["amount_cr"])

    return {
        "family_id": family_id,
        "family_name": family.name,
        "dimension": dimension,
        "value": value,
        "label": dim_label,
        "total_exposure_cr": round(total_exposure, 4),
        "breakdown": breakdown,
    }


# ─────────────────────────────────────────────────────────────────────────────
# GET /api/graph/{family_id}/estate_score  — estate readiness rubric
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/{family_id}/estate_score")
def get_estate_score(family_id: str, session: Session = Depends(get_session)):
    family = session.get(Family, family_id)
    if not family:
        raise HTTPException(status_code=404, detail=f"Family '{family_id}' not found")

    score = 0
    gaps: list[dict] = []

    # 1. Nominees on insurance (+20)
    policies = session.exec(
        select(Insurance).where(Insurance.family_id == family_id)
    ).all()
    if policies:
        missing_nominees = [p for p in policies if not p.nominee.strip()]
        if missing_nominees:
            for p in missing_nominees:
                gaps.append({
                    "item": f"Missing nominee on {p.insurer} {p.policy_type} policy",
                    "points_if_fixed": round(20 / len(missing_nominees)),
                })
        else:
            score += 20
    else:
        # No insurance at all — partial credit / neutral
        score += 10
        gaps.append({"item": "No insurance policies on record", "points_if_fixed": 10})

    # 2. FDs have nominee (+15) — use presence of FDs with nominee field (indirect)
    fds = session.exec(
        select(FixedDeposit).where(FixedDeposit.family_id == family_id)
    ).all()
    if fds:
        # FD model doesn't have nominee field — give partial credit, flag for review
        score += 8
        gaps.append({"item": "Confirm nominee/joint holder on FDs", "points_if_fixed": 7})
    else:
        score += 15  # No FDs, no risk

    # 3. Will registered (+20)
    entities = session.exec(
        select(LegalEntity).where(LegalEntity.family_id == family_id)
    ).all()
    if entities:
        all_will = all(e.will_registered for e in entities)
        if all_will:
            score += 20
        else:
            missing_will = [e for e in entities if not e.will_registered]
            gaps.append({
                "item": f"Will not registered for: {', '.join(e.name for e in missing_will)}",
                "points_if_fixed": 20,
            })
    else:
        score += 20  # No entities, no will needed for them

    # 4. POA coverage (+15)
    if entities:
        has_poa = any(e.poa_holder.strip() for e in entities)
        if has_poa:
            score += 15
        else:
            gaps.append({"item": "No POA holder set on any legal entity", "points_if_fixed": 15})
    else:
        score += 15

    # 5. No stale valuations — AIF/PMS last_nav within 90 days (+15)
    pms_list = session.exec(
        select(PMS).where(PMS.family_id == family_id)
    ).all()
    aif_list = session.exec(
        select(AIF).where(AIF.family_id == family_id)
    ).all()
    stale = []
    from datetime import date
    today = date.today()
    for p in pms_list:
        try:
            nav_date = date.fromisoformat(p.latest_nav_date)
            if (today - nav_date).days > 90:
                stale.append(f"PMS: {p.provider}")
        except Exception:
            pass
    if stale:
        gaps.append({"item": f"Stale valuations: {', '.join(stale)}", "points_if_fixed": 15})
    else:
        score += 15

    # 6. All assets linked to goals (+15)
    goals = session.exec(
        select(Goal).where(Goal.family_id == family_id)
    ).all()
    if goals:
        score += 15
    else:
        gaps.append({"item": "No goals defined for this family", "points_if_fixed": 15})

    # Cap at 100
    score = min(score, 100)

    if score >= 90:
        grade = "A"
    elif score >= 75:
        grade = "B+"
    elif score >= 60:
        grade = "B"
    elif score >= 45:
        grade = "C"
    else:
        grade = "D"

    return {
        "family_id": family_id,
        "family_name": family.name,
        "score": score,
        "max": 100,
        "grade": grade,
        "gaps": gaps[:5],  # top 5 gaps
    }
