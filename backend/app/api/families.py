from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.db.session import get_session
from app.models.nodes import Family, Individual, LegalEntity, Holding
from app.models.edges import Relationship

router = APIRouter()


@router.get("/{scenario}")
def list_families(scenario: str, session: Session = Depends(get_session)):
    rows = session.exec(
        select(Family).where(Family.scenario == scenario).order_by(Family.total_aum.desc())
    ).all()
    return rows


@router.get("/{scenario}/{family_id}")
def get_family_detail(scenario: str, family_id: str, session: Session = Depends(get_session)):
    fid = f"{scenario}_{family_id}"
    family = session.get(Family, fid)
    if not family:
        raise HTTPException(404, "Family not found")

    individuals = session.exec(
        select(Individual).where(Individual.family_id == fid)
    ).all()

    entities = session.exec(
        select(LegalEntity).where(LegalEntity.family_id == fid)
    ).all()

    holdings = session.exec(
        select(Holding, )
        .where(Holding.family_id == fid)
        .order_by(Holding.current_value.desc())
    ).all()

    relationships = session.exec(
        select(Relationship).where(Relationship.scenario == scenario)
        .where(
            (Relationship.from_node_id.in_([i.id for i in individuals] + [e.id for e in entities] + [fid])) |
            (Relationship.to_node_id.in_([i.id for i in individuals] + [e.id for e in entities] + [fid]))
        )
    ).all()

    # Enrich holdings with scheme info
    from app.models.nodes import MFScheme
    scheme_ids = list({h.scheme_id for h in holdings})
    schemes = {s.id: s for s in session.exec(
        select(MFScheme).where(MFScheme.id.in_(scheme_ids))
    ).all()}

    enriched_holdings = []
    for h in holdings:
        s = schemes.get(h.scheme_id)
        enriched_holdings.append({
            **h.model_dump(),
            "scheme_name": s.short_name if s else h.scheme_id,
            "scheme_category": s.category if s else "",
            "scheme_subcategory": s.subcategory if s else "",
            "nav": s.nav if s else 0,
            "one_year_return": s.one_year_return if s else 0,
        })

    # Totals
    total_invested = sum(h.invested_amount for h in holdings)
    total_current = sum(h.current_value for h in holdings)
    unrealized_gain = total_current - total_invested
    unrealized_pct = (unrealized_gain / total_invested * 100) if total_invested else 0

    return {
        "family": family,
        "individuals": individuals,
        "legal_entities": entities,
        "holdings": enriched_holdings,
        "relationships": relationships,
        "summary": {
            "total_invested": round(total_invested, 2),
            "total_current": round(total_current, 2),
            "unrealized_gain": round(unrealized_gain, 2),
            "unrealized_pct": round(unrealized_pct, 1),
            "total_holdings": len(holdings),
            "sip_count": sum(1 for h in holdings if h.sip_amount > 0),
            "monthly_sip": round(sum(h.sip_amount for h in holdings) / 1e5, 2),
        },
    }
