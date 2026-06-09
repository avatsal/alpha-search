"""
Analytics endpoints — aggregated views for charts and AI tools.
"""
from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from collections import defaultdict
from app.db.session import get_session
from app.models.nodes import Family, Holding, MFScheme, Individual

router = APIRouter()


def _holdings_with_schemes(scenario: str, session: Session):
    holdings = session.exec(select(Holding).where(Holding.scenario == scenario)).all()
    scheme_ids = list({h.scheme_id for h in holdings})
    schemes = {s.id: s for s in session.exec(
        select(MFScheme).where(MFScheme.id.in_(scheme_ids))
    ).all()}
    return holdings, schemes


@router.get("/{scenario}/aum-by-category")
def aum_by_category(scenario: str, session: Session = Depends(get_session)):
    holdings, schemes = _holdings_with_schemes(scenario, session)
    totals: dict[str, float] = defaultdict(float)
    for h in holdings:
        s = schemes.get(h.scheme_id)
        cat = s.category if s else "other"
        totals[cat] += h.current_value
    total = sum(totals.values())
    return [
        {"category": k, "value": round(v, 2), "pct": round(v / total * 100, 1) if total else 0}
        for k, v in sorted(totals.items(), key=lambda x: -x[1])
    ]


@router.get("/{scenario}/aum-by-amc")
def aum_by_amc(scenario: str, session: Session = Depends(get_session)):
    holdings, schemes = _holdings_with_schemes(scenario, session)
    totals: dict[str, float] = defaultdict(float)
    for h in holdings:
        s = schemes.get(h.scheme_id)
        amc = s.amc if s else "Other"
        totals[amc] += h.current_value
    total = sum(totals.values())
    return sorted(
        [{"amc": k, "value": round(v, 2), "pct": round(v / total * 100, 1) if total else 0}
         for k, v in totals.items()],
        key=lambda x: -x["value"]
    )


@router.get("/{scenario}/top-schemes")
def top_schemes(scenario: str, n: int = 5, session: Session = Depends(get_session)):
    holdings, schemes = _holdings_with_schemes(scenario, session)
    totals: dict[str, float] = defaultdict(float)
    for h in holdings:
        totals[h.scheme_id] += h.current_value
    top = sorted(totals.items(), key=lambda x: -x[1])[:n]
    result = []
    for sid, val in top:
        s = schemes.get(sid)
        result.append({
            "scheme_id": sid,
            "name": s.short_name if s else sid,
            "amc": s.amc if s else "",
            "category": s.category if s else "",
            "aum": round(val, 2),
            "one_year_return": s.one_year_return if s else 0,
        })
    return result


@router.get("/{scenario}/revenue-by-advisor")
def revenue_by_advisor(scenario: str, session: Session = Depends(get_session)):
    holdings, schemes = _holdings_with_schemes(scenario, session)
    families = {f.id: f for f in session.exec(
        select(Family).where(Family.scenario == scenario)
    ).all()}

    advisor_aum: dict[str, float] = defaultdict(float)
    advisor_rev: dict[str, float] = defaultdict(float)
    for h in holdings:
        fam = families.get(h.family_id)
        s = schemes.get(h.scheme_id)
        if not fam or not s:
            continue
        adv = fam.advisor
        advisor_aum[adv] += h.current_value
        advisor_rev[adv] += h.current_value * s.advisory_fee_rate / 100

    return sorted(
        [{"advisor": k, "aum": round(advisor_aum[k], 2), "revenue": round(advisor_rev[k], 4)}
         for k in advisor_aum],
        key=lambda x: -x["aum"]
    )


@router.get("/{scenario}/family-summaries")
def family_summaries(scenario: str, session: Session = Depends(get_session)):
    families = session.exec(
        select(Family).where(Family.scenario == scenario).order_by(Family.total_aum.desc())
    ).all()
    holdings_all = session.exec(select(Holding).where(Holding.scenario == scenario)).all()
    scheme_ids = list({h.scheme_id for h in holdings_all})
    schemes = {s.id: s for s in session.exec(
        select(MFScheme).where(MFScheme.id.in_(scheme_ids))
    ).all()}

    by_family: dict[str, list[Holding]] = defaultdict(list)
    for h in holdings_all:
        by_family[h.family_id].append(h)

    result = []
    for fam in families:
        hs = by_family.get(fam.id, [])
        cat_aum: dict[str, float] = defaultdict(float)
        invested = sum(h.invested_amount for h in hs)
        current = sum(h.current_value for h in hs)
        for h in hs:
            s = schemes.get(h.scheme_id)
            cat_aum[s.category if s else "other"] += h.current_value

        # Weighted average XIRR
        xirr = (sum(h.xirr * h.current_value for h in hs) / current) if current else 0

        equity = sum(v for k, v in cat_aum.items() if k in ("equity", "elss", "index"))
        hybrid = sum(v for k, v in cat_aum.items() if k in ("hybrid",))
        debt = sum(v for k, v in cat_aum.items() if k in ("debt", "liquid"))
        total = max(current, 0.001)

        result.append({
            "id": fam.id,
            "slug": fam.slug,
            "name": fam.name,
            "primary_contact": fam.primary_contact,
            "advisor": fam.advisor,
            "risk_profile": fam.risk_profile,
            "city": fam.city,
            "industry": fam.industry,
            "total_invested": round(invested, 2),
            "total_current": round(current, 2),
            "total_aum": round(current, 2),
            "xirr": round(xirr, 1),
            "schemes_count": len({h.scheme_id for h in hs}),
            "equity_pct": round(equity / total * 100, 1),
            "hybrid_pct": round(hybrid / total * 100, 1),
            "debt_pct": round(debt / total * 100, 1),
        })
    return result
