"""
Single-call endpoint that powers the dashboard page — avoids waterfall fetches.
"""
from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from collections import defaultdict
from app.db.session import get_session
from app.models.nodes import Family, Holding, MFScheme
from app.models.metrics import MonthlyMetric

router = APIRouter()


@router.get("/{scenario}")
def get_dashboard(scenario: str, session: Session = Depends(get_session)):
    # --- raw data ---
    families = session.exec(select(Family).where(Family.scenario == scenario)).all()
    holdings = session.exec(select(Holding).where(Holding.scenario == scenario)).all()
    scheme_ids = list({h.scheme_id for h in holdings})
    schemes = {s.id: s for s in session.exec(
        select(MFScheme).where(MFScheme.id.in_(scheme_ids))
    ).all()}
    monthly = session.exec(
        select(MonthlyMetric)
        .where(MonthlyMetric.scenario == scenario)
        .order_by(MonthlyMetric.month_order)
    ).all()

    # --- totals ---
    total_current = sum(h.current_value for h in holdings)
    total_invested = sum(h.invested_amount for h in holdings)
    total_revenue = sum(
        h.current_value * (schemes[h.scheme_id].advisory_fee_rate / 100)
        for h in holdings if h.scheme_id in schemes
    )
    monthly_sip = sum(h.sip_amount for h in holdings) / 1e5  # lakh ₹

    # --- allocation by category ---
    cat_aum: dict[str, float] = defaultdict(float)
    for h in holdings:
        s = schemes.get(h.scheme_id)
        cat_aum[s.category if s else "other"] += h.current_value

    # --- AMC distribution ---
    amc_aum: dict[str, float] = defaultdict(float)
    for h in holdings:
        s = schemes.get(h.scheme_id)
        amc_aum[s.amc if s else "Other"] += h.current_value

    # --- advisor split ---
    fam_map = {f.id: f for f in families}
    adv_aum: dict[str, float] = defaultdict(float)
    adv_rev: dict[str, float] = defaultdict(float)
    for h in holdings:
        fam = fam_map.get(h.family_id)
        s = schemes.get(h.scheme_id)
        if not fam or not s:
            continue
        adv_aum[fam.advisor] += h.current_value
        adv_rev[fam.advisor] += h.current_value * s.advisory_fee_rate / 100

    # --- top families ---
    by_fam: dict[str, list[Holding]] = defaultdict(list)
    for h in holdings:
        by_fam[h.family_id].append(h)

    top_families = []
    for fam in sorted(families, key=lambda f: -(sum(h.current_value for h in by_fam.get(f.id, [])))):
        hs = by_fam.get(fam.id, [])
        curr = sum(h.current_value for h in hs)
        inv = sum(h.invested_amount for h in hs)
        xirr = (sum(h.xirr * h.current_value for h in hs) / curr) if curr else 0
        top_families.append({
            "id": fam.id,
            "slug": fam.slug,
            "name": fam.name,
            "advisor": fam.advisor,
            "city": fam.city,
            "risk_profile": fam.risk_profile,
            "total_aum": round(curr, 2),
            "total_invested": round(inv, 2),
            "xirr": round(xirr, 1),
            "schemes_count": len({h.scheme_id for h in hs}),
        })

    # --- top schemes ---
    scheme_aum: dict[str, float] = defaultdict(float)
    for h in holdings:
        scheme_aum[h.scheme_id] += h.current_value
    top_5_schemes = []
    for sid, val in sorted(scheme_aum.items(), key=lambda x: -x[1])[:5]:
        s = schemes.get(sid)
        top_5_schemes.append({
            "id": sid,
            "name": s.short_name if s else sid,
            "amc": s.amc if s else "",
            "category": s.category if s else "",
            "aum": round(val, 2),
            "one_year_return": s.one_year_return if s else 0,
            "risk_level": s.risk_level if s else "",
        })

    return {
        "totals": {
            "total_aum": round(total_current, 2),
            "total_invested": round(total_invested, 2),
            "total_revenue_annual": round(total_revenue, 4),
            "monthly_revenue": round(total_revenue / 12, 4),
            "total_families": len(families),
            "total_holdings": len(holdings),
            "active_sips": sum(1 for h in holdings if h.sip_amount > 0),
            "monthly_sip_lakh": round(monthly_sip, 2),
        },
        "monthly_metrics": [
            {"month": m.month, "month_order": m.month_order,
             "aum": m.aum, "net_flows": m.net_flows, "revenue": m.revenue}
            for m in monthly
        ],
        "allocation_by_category": [
            {"category": k, "value": round(v, 2),
             "pct": round(v / max(total_current, 0.001) * 100, 1)}
            for k, v in sorted(cat_aum.items(), key=lambda x: -x[1])
        ],
        "amc_distribution": sorted(
            [{"amc": k, "value": round(v, 2)} for k, v in amc_aum.items()],
            key=lambda x: -x["value"]
        ),
        "advisor_split": sorted(
            [{"advisor": k, "aum": round(adv_aum[k], 2), "revenue": round(adv_rev[k], 4)}
             for k in adv_aum],
            key=lambda x: -x["aum"]
        ),
        "top_families": top_families[:8],
        "top_schemes": top_5_schemes,
    }
