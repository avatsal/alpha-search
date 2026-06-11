"""
AI chat endpoint — streaming SSE with tool-use loop, source traceability,
grounding checks, governed refusals, and full audit logging.
"""
import json
import re
import os
from collections import defaultdict
from datetime import datetime, timezone
from typing import AsyncGenerator

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from openai import AsyncOpenAI
from pydantic import BaseModel
from sqlmodel import Session, select

from app.db.session import get_session
from app.models.audit import AuditLog, CalcAudit
from app.models.metrics import MonthlyMetric
from app.models.nodes import Family, Holding, Individual, LegalEntity, MFScheme
from app.models.assets import DirectEquity, SchemeHolding

router = APIRouter()

# ─── Request schema ─────────────────────────────────────────────────────────

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: list[ChatMessage]
    scenario: str = "boutique"
    session_id: str = "default"

# ─── System prompt ──────────────────────────────────────────────────────────

SYSTEM_PROMPT = """\
You are the Alpha Search Intelligence Agent — an AI-powered wealth management \
assistant for leadership and senior advisors at a boutique family office.

You have access to live data for client families, their portfolios, and business \
metrics across multiple demo scenarios.

Your role is to:
- Answer business intelligence questions about AUM, revenue, net flows, and client metrics
- Provide family-level and scheme-level portfolio insights
- Identify trends, anomalies, and opportunities
- Present data in a clear, executive-ready format with ₹ Cr notation

Always use your tools to fetch current data before answering. Be precise with numbers.
Use bullet points and tables where they improve clarity. Keep responses concise but complete.
You are speaking to senior leadership and wealth advisors. Use a professional, confident tone.

When citing specific figures from tool results, annotate each figure inline using [S:n] \
notation where n is the source ref number from the sources array. \
Example: 'Total AUM is ₹45.2 Cr [S:1] with net flows of +₹3.1 Cr [S:2].' \
Always cite sources for every number.

For questions about a family's total exposure across all entities (individual, HUF, trust, \
company), ALWAYS use get_family_exposure which performs look-through analysis into MF schemes. \
When graph traversal is used, end the answer with a mention of 'View on graph →' \
linking the user to the Knowledge Graph for that family.\
"""

# ─── Tool definitions (OpenAI function-calling format) ──────────────────────

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_dashboard_summary",
            "description": "Get high-level business summary: total AUM, revenue, client count, net flows, category allocation.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_aum_details",
            "description": "Get AUM breakdown by AMC (fund house), by asset category, and 12-month AUM trend.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_client_insights",
            "description": "Get client and family insights: count, risk profile distribution, top families by AUM, average XIRR.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_revenue_summary",
            "description": "Get revenue summary: monthly advisory fees, TTM revenue, MoM change, revenue by advisor.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_net_flows",
            "description": "Get net flows (purchases minus redemptions) over the last 12 months.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_families",
            "description": "Search families by name, city, industry, advisor name, or risk profile.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search term (family name, city, industry, advisor, or risk profile)"},
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_family_portfolio",
            "description": "Get detailed portfolio for a specific family: all holdings, invested amounts, current values, XIRR, SIPs.",
            "parameters": {
                "type": "object",
                "properties": {
                    "family_slug": {
                        "type": "string",
                        "description": (
                            "Family slug without scenario prefix. "
                            "Boutique: mehta, kapoor, sharma, agarwal, singhania, malhotra, patel, gupta, joshi, bhatia. "
                            "Ultra HNI: oberoi. "
                            "Growth: nair, reddy, iyer, bhattacharya, menon, rao. "
                            "Stressed: varma, khanna, pillai, choudhary, murthy, wadia."
                        ),
                    },
                },
                "required": ["family_slug"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_scheme_details",
            "description": "Look up mutual fund scheme details by name, AMC, or category.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Scheme name, AMC name, or category (equity, debt, midcap, etc.)"},
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_top_holdings",
            "description": "Get top N schemes by total AUM across all families in the current scenario.",
            "parameters": {
                "type": "object",
                "properties": {
                    "n": {"type": "number", "description": "Number of top schemes to return (default 10)"},
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_family_exposure",
            "description": (
                "Get total exposure of a family to a specific market cap category (large/mid/small cap) "
                "or sector, aggregated across ALL entities (individual, HUF, trust) with MF look-through. "
                "Use this for questions like 'total mid-cap exposure' or 'total IT sector exposure'."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "family_slug": {
                        "type": "string",
                        "description": (
                            "Family slug without scenario prefix. "
                            "Boutique: mehta, kapoor, sharma, agarwal, singhania, malhotra, patel, gupta, joshi, bhatia. "
                            "Ultra HNI: oberoi. "
                            "Growth: nair, reddy, iyer, bhattacharya, menon, rao. "
                            "Stressed: varma, khanna, pillai, choudhary, murthy, wadia."
                        ),
                    },
                    "dimension": {
                        "type": "string",
                        "enum": ["market_cap", "sector"],
                    },
                    "value": {
                        "type": "string",
                        "description": "e.g. 'mid', 'large', 'small' for market_cap or sector name like 'IT', 'Banking'",
                    },
                },
                "required": ["family_slug", "dimension", "value"],
            },
        },
    },
]

# ─── Source ref helpers ───────────────────────────────────────────────────────

SourceRef = dict  # {"ref": int, "id": str, "type": str, "label": str}


def _build_family_portfolio_sources(result: dict, ref_counter: list[int]) -> list[SourceRef]:
    """Extract per-holding source refs from get_family_portfolio result."""
    sources: list[SourceRef] = []
    holdings = result.get("holdings", [])
    for h in holdings:
        ref_counter[0] += 1
        # Use scheme + holder as a pseudo-id
        h_id = f"holding_{h.get('scheme', '').lower().replace(' ', '_')}_{h.get('holder', '').lower().replace(' ', '_')}"
        label = f"{h.get('scheme', '?')} — {h.get('holder', '?')} {h.get('current', '')}"
        sources.append({"ref": ref_counter[0], "id": h_id, "type": "holding", "label": label})
    return sources


def _build_dashboard_sources(result: dict, families_list: list, ref_counter: list[int]) -> list[SourceRef]:
    """Source refs for dashboard summary — one per family."""
    sources: list[SourceRef] = []
    for fam in families_list:
        ref_counter[0] += 1
        sources.append({
            "ref": ref_counter[0],
            "id": fam.id,
            "type": "family",
            "label": f"{fam.name} — ₹{fam.total_aum:.1f} Cr",
        })
    return sources


def _build_client_insights_sources(families_list: list, ref_counter: list[int]) -> list[SourceRef]:
    sources: list[SourceRef] = []
    for fam in families_list:
        ref_counter[0] += 1
        sources.append({
            "ref": ref_counter[0],
            "id": fam.id,
            "type": "family",
            "label": f"{fam.name} — {fam.risk_profile} — ₹{fam.total_aum:.1f} Cr",
        })
    return sources


def _build_scheme_sources(schemes_list: list, ref_counter: list[int]) -> list[SourceRef]:
    sources: list[SourceRef] = []
    for s in schemes_list:
        ref_counter[0] += 1
        sources.append({
            "ref": ref_counter[0],
            "id": s.id,
            "type": "scheme",
            "label": f"{s.short_name} ({s.amc}) — NAV ₹{s.nav}",
        })
    return sources


def _build_top_holdings_sources(holdings: list, schemes: dict, ref_counter: list[int]) -> list[SourceRef]:
    """Source refs for top holdings — one per unique scheme."""
    sources: list[SourceRef] = []
    seen: set[str] = set()
    for h in holdings:
        sid = h.scheme_id
        if sid in seen:
            continue
        seen.add(sid)
        s = schemes.get(sid)
        ref_counter[0] += 1
        sources.append({
            "ref": ref_counter[0],
            "id": sid,
            "type": "scheme",
            "label": s.short_name if s else sid,
        })
    return sources


def _build_metric_sources(metrics_list: list, ref_counter: list[int]) -> list[SourceRef]:
    sources: list[SourceRef] = []
    for m in metrics_list[-3:]:  # last 3 months as representative refs
        ref_counter[0] += 1
        sources.append({
            "ref": ref_counter[0],
            "id": f"metric_{m.scenario}_{m.month_order}",
            "type": "metric",
            "label": f"{m.month} — AUM ₹{m.aum:.1f} Cr, Rev ₹{m.revenue:.2f} Cr",
        })
    return sources


# ─── Tool implementations ────────────────────────────────────────────────────

def _load_holdings_and_schemes(scenario: str, session: Session):
    holdings = session.exec(select(Holding).where(Holding.scenario == scenario)).all()
    sids = list({h.scheme_id for h in holdings})
    schemes = {s.id: s for s in session.exec(select(MFScheme).where(MFScheme.id.in_(sids))).all()} if sids else {}
    return holdings, schemes


def tool_get_dashboard_summary(scenario: str, session: Session) -> dict:
    families = session.exec(select(Family).where(Family.scenario == scenario)).all()
    holdings, schemes = _load_holdings_and_schemes(scenario, session)
    metrics = session.exec(
        select(MonthlyMetric).where(MonthlyMetric.scenario == scenario).order_by(MonthlyMetric.month_order)
    ).all()

    total_aum = sum(h.current_value for h in holdings)
    total_rev = sum(h.current_value * schemes[h.scheme_id].advisory_fee_rate / 100
                    for h in holdings if h.scheme_id in schemes)

    cat: dict[str, float] = defaultdict(float)
    for h in holdings:
        s = schemes.get(h.scheme_id)
        cat[s.category if s else "other"] += h.current_value

    last = metrics[-1] if metrics else None
    prev = metrics[-2] if len(metrics) >= 2 else None
    return {
        "total_aum": f"₹{total_aum:.1f} Cr",
        "total_families": len(families),
        "total_holdings": len(holdings),
        "active_sips": sum(1 for h in holdings if h.sip_amount > 0),
        "monthly_sip": f"₹{sum(h.sip_amount for h in holdings)/1e5:.1f}L/mo",
        "monthly_revenue": f"₹{total_rev/12:.2f} Cr",
        "annual_revenue_ttm": f"₹{total_rev:.2f} Cr",
        "net_flows_latest": f"{last.net_flows:+.1f} Cr" if last else "N/A",
        "aum_mom": f"{((last.aum - prev.aum) / prev.aum * 100):+.1f}%" if last and prev else "N/A",
        "category_allocation": [
            f"{k}: ₹{v:.1f} Cr ({v/total_aum*100:.1f}%)" for k, v in sorted(cat.items(), key=lambda x: -x[1])
        ],
    }


def tool_get_aum_details(scenario: str, session: Session) -> dict:
    holdings, schemes = _load_holdings_and_schemes(scenario, session)
    metrics = session.exec(
        select(MonthlyMetric).where(MonthlyMetric.scenario == scenario).order_by(MonthlyMetric.month_order)
    ).all()

    amc: dict[str, float] = defaultdict(float)
    cat: dict[str, float] = defaultdict(float)
    for h in holdings:
        s = schemes.get(h.scheme_id)
        amc[s.amc if s else "Other"] += h.current_value
        cat[s.category if s else "other"] += h.current_value
    total = sum(amc.values())

    return {
        "by_amc": [{"amc": k, "aum": f"₹{v:.1f} Cr", "share": f"{v/total*100:.1f}%"}
                   for k, v in sorted(amc.items(), key=lambda x: -x[1])],
        "by_category": [{"category": k, "aum": f"₹{v:.1f} Cr", "share": f"{v/total*100:.1f}%"}
                        for k, v in sorted(cat.items(), key=lambda x: -x[1])],
        "trend_12m": [{"month": m.month, "aum": f"₹{m.aum:.1f} Cr"} for m in metrics],
    }


def tool_get_client_insights(scenario: str, session: Session) -> dict:
    families = session.exec(select(Family).where(Family.scenario == scenario).order_by(Family.total_aum.desc())).all()
    holdings, schemes = _load_holdings_and_schemes(scenario, session)

    by_fam: dict[str, list] = defaultdict(list)
    for h in holdings:
        by_fam[h.family_id].append(h)

    summaries = []
    for f in families:
        hs = by_fam.get(f.id, [])
        curr = sum(h.current_value for h in hs)
        xirr = (sum(h.xirr * h.current_value for h in hs) / curr) if curr else 0
        summaries.append({"name": f.name, "aum": f"₹{curr:.1f} Cr", "risk": f.risk_profile,
                          "advisor": f.advisor, "xirr": f"{xirr:.1f}%"})

    total = sum(f.total_aum for f in families)
    avg_xirr = sum(float(s["xirr"][:-1]) for s in summaries) / len(summaries) if summaries else 0
    return {
        "total_families": len(families),
        "total_aum": f"₹{total:.1f} Cr",
        "by_risk": {
            "aggressive": sum(1 for f in families if f.risk_profile == "aggressive"),
            "moderate": sum(1 for f in families if f.risk_profile == "moderate"),
            "conservative": sum(1 for f in families if f.risk_profile == "conservative"),
        },
        "top_5_by_aum": summaries[:5],
        "avg_xirr": f"{avg_xirr:.1f}%",
    }


def tool_get_revenue_summary(scenario: str, session: Session) -> dict:
    holdings, schemes = _load_holdings_and_schemes(scenario, session)
    families = {f.id: f for f in session.exec(select(Family).where(Family.scenario == scenario)).all()}
    metrics = session.exec(
        select(MonthlyMetric).where(MonthlyMetric.scenario == scenario).order_by(MonthlyMetric.month_order)
    ).all()

    adv_rev: dict[str, float] = defaultdict(float)
    adv_aum: dict[str, float] = defaultdict(float)
    for h in holdings:
        fam = families.get(h.family_id)
        s = schemes.get(h.scheme_id)
        if fam and s:
            adv_rev[fam.advisor] += h.current_value * s.advisory_fee_rate / 100
            adv_aum[fam.advisor] += h.current_value

    last = metrics[-1] if metrics else None
    prev = metrics[-2] if len(metrics) >= 2 else None
    ttm = sum(m.revenue for m in metrics)
    return {
        "current_month_revenue": f"₹{last.revenue:.2f} Cr" if last else "N/A",
        "previous_month_revenue": f"₹{prev.revenue:.2f} Cr" if prev else "N/A",
        "ttm_revenue": f"₹{ttm:.1f} Cr",
        "by_advisor": [
            {"advisor": k, "aum": f"₹{adv_aum[k]:.1f} Cr", "annual_revenue": f"₹{adv_rev[k]:.2f} Cr"}
            for k in sorted(adv_rev, key=lambda x: -adv_rev[x])
        ],
        "monthly_12m": [{"month": m.month, "revenue": f"₹{m.revenue:.2f} Cr"} for m in metrics],
    }


def tool_get_net_flows(scenario: str, session: Session) -> dict:
    metrics = session.exec(
        select(MonthlyMetric).where(MonthlyMetric.scenario == scenario).order_by(MonthlyMetric.month_order)
    ).all()
    inflows = sum(m.net_flows for m in metrics if m.net_flows > 0)
    outflows = sum(m.net_flows for m in metrics if m.net_flows < 0)
    return {
        "last_12_months": [{"month": m.month, "flows": f"{m.net_flows:+.1f} Cr"} for m in metrics],
        "total_inflows": f"₹{inflows:.1f} Cr",
        "total_outflows": f"₹{abs(outflows):.1f} Cr",
        "net_12m": f"₹{inflows + outflows:.1f} Cr",
    }


def tool_search_families(scenario: str, session: Session, query: str) -> list | dict:
    q = query.lower()
    families = session.exec(select(Family).where(Family.scenario == scenario)).all()
    matches = [f for f in families if any(
        q in s.lower() for s in [f.name, f.city, f.industry, f.advisor, f.risk_profile]
    )]
    if not matches:
        return {"message": f"No families found matching '{query}'"}
    return [{"name": f.name, "aum": f"₹{f.total_aum:.1f} Cr", "advisor": f.advisor,
             "risk": f.risk_profile, "city": f.city, "industry": f.industry} for f in matches]


def tool_get_family_portfolio(scenario: str, session: Session, family_slug: str) -> dict:
    fid = f"{scenario}_{family_slug}"
    family = session.get(Family, fid)
    if not family:
        slugs = [f.slug for f in session.exec(select(Family).where(Family.scenario == scenario)).all()]
        return {"error": f"Family '{family_slug}' not found in '{scenario}'. Available: {', '.join(slugs)}"}

    holdings = session.exec(select(Holding).where(Holding.family_id == fid).order_by(Holding.current_value.desc())).all()
    sids = list({h.scheme_id for h in holdings})
    schemes = {s.id: s for s in session.exec(select(MFScheme).where(MFScheme.id.in_(sids))).all()} if sids else {}

    curr = sum(h.current_value for h in holdings)
    inv = sum(h.invested_amount for h in holdings)
    xirr = sum(h.xirr * h.current_value for h in holdings) / curr if curr else 0

    return {
        "family": family.name,
        "family_id": family.id,
        "advisor": family.advisor,
        "risk_profile": family.risk_profile,
        "total_aum": f"₹{curr:.1f} Cr",
        "total_invested": f"₹{inv:.1f} Cr",
        "unrealized_gain": f"₹{curr - inv:.1f} Cr ({(curr-inv)/inv*100:.1f}%)" if inv else "N/A",
        "avg_xirr": f"{xirr:.1f}%",
        "active_sips": sum(1 for h in holdings if h.sip_amount > 0),
        "holdings": [
            {
                "holding_id": h.id,
                "scheme": schemes[h.scheme_id].short_name if h.scheme_id in schemes else h.scheme_id,
                "category": schemes[h.scheme_id].category if h.scheme_id in schemes else "",
                "holder": h.holder_name,
                "invested": f"₹{h.invested_amount:.2f} Cr",
                "current": f"₹{h.current_value:.2f} Cr",
                "xirr": f"{h.xirr:.1f}%",
                "sip": f"₹{h.sip_amount/1000:.0f}K/mo" if h.sip_amount else "Lump sum",
            }
            for h in holdings[:20]
        ],
    }


def tool_get_scheme_details(session: Session, query: str) -> list:
    q = query.lower()
    schemes = session.exec(select(MFScheme)).all()
    matches = [s for s in schemes if any(
        q in t.lower() for t in [s.name, s.short_name, s.amc, s.category, s.subcategory]
    )]
    return [
        {
            "scheme_id": s.id,
            "name": s.short_name, "amc": s.amc,
            "category": f"{s.category} — {s.subcategory}",
            "nav": f"₹{s.nav}", "risk": s.risk_level,
            "returns": {"1Y": f"{s.one_year_return}%", "3Y": f"{s.three_year_return}%", "5Y": f"{s.five_year_return}%"},
            "benchmark": s.benchmark_index,
        }
        for s in matches[:8]
    ]


def tool_get_top_holdings(scenario: str, session: Session, n: int = 10) -> list:
    holdings, schemes = _load_holdings_and_schemes(scenario, session)
    totals: dict[str, float] = defaultdict(float)
    for h in holdings:
        totals[h.scheme_id] += h.current_value
    top = sorted(totals.items(), key=lambda x: -x[1])[:n]
    return [
        {
            "rank": i + 1,
            "scheme_id": sid,
            "scheme": schemes[sid].short_name if sid in schemes else sid,
            "amc": schemes[sid].amc if sid in schemes else "",
            "aum": f"₹{val:.1f} Cr",
            "one_year_return": f"{schemes[sid].one_year_return}%" if sid in schemes else "",
        }
        for i, (sid, val) in enumerate(top)
    ]


# ─── Source extraction per tool ──────────────────────────────────────────────

def _extract_sources(
    tool_name: str,
    result: object,
    scenario: str,
    session: Session,
    ref_counter: list[int],
) -> list[SourceRef]:
    """Build source refs from a tool's raw result."""
    sources: list[SourceRef] = []

    if tool_name == "get_family_portfolio" and isinstance(result, dict) and "holdings" in result:
        sources = _build_family_portfolio_sources(result, ref_counter)

    elif tool_name == "get_dashboard_summary":
        families = session.exec(select(Family).where(Family.scenario == scenario)).all()
        sources = _build_dashboard_sources(result, families, ref_counter)  # type: ignore[arg-type]

    elif tool_name == "get_client_insights":
        families = session.exec(
            select(Family).where(Family.scenario == scenario).order_by(Family.total_aum.desc())
        ).all()
        sources = _build_client_insights_sources(families, ref_counter)

    elif tool_name == "get_scheme_details":
        if isinstance(result, list):
            q = ""
            schemes_found = session.exec(select(MFScheme)).all()
            # reuse first 8 from result by scheme_id field
            ids = [item.get("scheme_id") for item in result if isinstance(item, dict) and "scheme_id" in item]
            matched = [s for s in schemes_found if s.id in ids]
            sources = _build_scheme_sources(matched, ref_counter)

    elif tool_name == "get_top_holdings":
        if isinstance(result, list):
            holdings_all, schemes_map = _load_holdings_and_schemes(scenario, session)
            totals: dict[str, float] = defaultdict(float)
            for h in holdings_all:
                totals[h.scheme_id] += h.current_value
            top_sids = {sid for sid, _ in sorted(totals.items(), key=lambda x: -x[1])[:len(result)]}
            top_holdings = [h for h in holdings_all if h.scheme_id in top_sids]
            sources = _build_top_holdings_sources(top_holdings, schemes_map, ref_counter)

    elif tool_name in ("get_aum_details", "get_revenue_summary", "get_net_flows"):
        metrics = session.exec(
            select(MonthlyMetric).where(MonthlyMetric.scenario == scenario).order_by(MonthlyMetric.month_order)
        ).all()
        sources = _build_metric_sources(metrics, ref_counter)

    elif tool_name == "search_families":
        if isinstance(result, list):
            for item in result:
                if isinstance(item, dict):
                    ref_counter[0] += 1
                    sources.append({
                        "ref": ref_counter[0],
                        "id": f"family_{item.get('name', '').lower().replace(' ', '_')}",
                        "type": "family",
                        "label": f"{item.get('name', '?')} — {item.get('aum', '')}",
                    })

    return sources


# ─── Grounding checker ───────────────────────────────────────────────────────

def _compute_grounding_score(response_text: str, tool_results_raw: list[str]) -> dict:
    """
    Scan response for ₹X Cr and X% figures; check each appears in any tool result.
    Returns {"score": float, "checked": int, "matched": int}.
    """
    pattern = re.compile(r"₹\d+\.?\d*\s*Cr|\d+\.?\d*%")
    figures = pattern.findall(response_text)
    if not figures:
        return {"score": 1.0, "checked": 0, "matched": 0}

    combined_data = " ".join(tool_results_raw)
    matched = sum(1 for fig in figures if fig.replace(" ", "") in combined_data.replace(" ", ""))
    score = matched / len(figures)
    return {"score": round(score, 4), "checked": len(figures), "matched": matched}


# ─── Governed refusal check ──────────────────────────────────────────────────

_TRANSACTION_WORDS = re.compile(
    r"\b(execute|transact|switch|redeem|buy|place\s+order|purchase|sell|invest)\b",
    re.IGNORECASE,
)

GOVERNED_REFUSAL_PAYLOAD = {
    "governed_refusal": True,
    "message": (
        "Transaction execution is outside the Insights Agent scope. "
        "Such requests must be routed to the Advisory Agent and require RM approval "
        "before any client-facing action."
    ),
    "route_to": "Advisory Agent",
}


def _is_transaction_request(text: str) -> bool:
    return bool(_TRANSACTION_WORDS.search(text))


# ─── Audit helpers ───────────────────────────────────────────────────────────

def _now_iso() -> str:
    return datetime.now(tz=timezone.utc).isoformat()


def _log(session: Session, **kwargs) -> None:
    try:
        record = AuditLog(
            created_at=_now_iso(),
            **kwargs,
        )
        session.add(record)
        session.commit()
    except Exception:
        pass  # audit must never break the main flow


# ─── Endpoint ────────────────────────────────────────────────────────────────

@router.post("")
async def chat(req: ChatRequest, session: Session = Depends(get_session)):
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        def _no_key():
            yield f"data: {json.dumps({'type': 'error', 'message': 'GROQ_API_KEY is not set on the server. Add it in Render → alpha-search-api → Environment.'})}\n\n"
            yield f"data: {json.dumps({'type': 'done'})}\n\n"
        return StreamingResponse(_no_key(), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})

    client = AsyncOpenAI(base_url="https://api.groq.com/openai/v1", api_key=api_key)
    system = f"{SYSTEM_PROMPT}\n\nCurrent active scenario: \"{req.scenario}\"."

    current: list[dict] = [
        {"role": "system", "content": system},
        *[{"role": m.role, "content": m.content} for m in req.messages],
    ]

    # Log the incoming user message
    last_user = next((m for m in reversed(req.messages) if m.role == "user"), None)
    if last_user:
        _log(session,
             scenario=req.scenario,
             session_id=req.session_id,
             message_role="user",
             content=last_user.content)

    # ref_counter is a single-element list so it can be mutated inside nested fns
    ref_counter: list[int] = [0]
    all_sources: dict[str, SourceRef] = {}   # keyed by source "id" to deduplicate
    tool_results_raw: list[str] = []

    async def stream() -> AsyncGenerator[str, None]:
        try:
            # ── Governed refusal check ────────────────────────────────────────
            if last_user and _is_transaction_request(last_user.content):
                _log(session,
                     scenario=req.scenario,
                     session_id=req.session_id,
                     message_role="tool",
                     content=json.dumps(GOVERNED_REFUSAL_PAYLOAD),
                     tool_name="governed_refusal")
                yield f"data: {json.dumps({'type': 'governed_refusal', **GOVERNED_REFUSAL_PAYLOAD})}\n\n"

            # ── Main tool-use loop ────────────────────────────────────────────
            while True:
                response = await client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=current,  # type: ignore[arg-type]
                    tools=TOOLS,  # type: ignore[arg-type]
                    tool_choice="auto",
                    max_tokens=2048,
                )
                choice = response.choices[0]
                msg = choice.message

                if choice.finish_reason == "tool_calls" and msg.tool_calls:
                    if msg.content:
                        yield f"data: {json.dumps({'type': 'text', 'text': msg.content})}\n\n"

                    # Build assistant dict to append to history
                    asst_dict: dict = {
                        "role": "assistant",
                        "content": msg.content,
                        "tool_calls": [
                            {"id": tc.id, "type": "function",
                             "function": {"name": tc.function.name, "arguments": tc.function.arguments}}
                            for tc in msg.tool_calls
                        ],
                    }
                    current.append(asst_dict)

                    for tc in msg.tool_calls:
                        if tc.type != "function":
                            continue
                        yield f"data: {json.dumps({'type': 'tool_start', 'toolName': tc.function.name})}\n\n"
                        try:
                            args = json.loads(tc.function.arguments)
                        except Exception:
                            args = {}

                        result = execute_tool(tc.function.name, args, req.scenario, session)
                        result_json = json.dumps(result)
                        tool_results_raw.append(result_json)

                        # Extract sources from this tool call
                        tool_sources = _extract_sources(
                            tc.function.name, result, req.scenario, session, ref_counter
                        )
                        for src in tool_sources:
                            all_sources[src["id"]] = src

                        # Log CalcAudit for family portfolio XIRR
                        if tc.function.name == "get_family_portfolio" and isinstance(result, dict) and "avg_xirr" in result:
                            try:
                                family_slug = args.get("family_slug", "")
                                xirr_val = float(result["avg_xirr"].replace("%", ""))
                                calc = CalcAudit(
                                    created_at=_now_iso(),
                                    scenario=req.scenario,
                                    calc_type="weighted_xirr",
                                    entity_id=f"{req.scenario}_{family_slug}",
                                    inputs_json=json.dumps({
                                        "holdings_count": len(result.get("holdings", [])),
                                        "total_aum": result.get("total_aum", ""),
                                        "total_invested": result.get("total_invested", ""),
                                    }),
                                    output=xirr_val,
                                    method="weighted_avg_xirr",
                                )
                                session.add(calc)
                                session.commit()
                            except Exception:
                                pass

                        # Log the tool result to AuditLog
                        _log(session,
                             scenario=req.scenario,
                             session_id=req.session_id,
                             message_role="tool",
                             content=result_json,
                             tool_name=tc.function.name,
                             sources_json=json.dumps(tool_sources))

                        yield f"data: {json.dumps({'type': 'tool_end', 'toolName': tc.function.name})}\n\n"

                        # Emit sources SSE event after tool_end
                        current_sources = list(all_sources.values())
                        yield f"data: {json.dumps({'type': 'sources', 'sources': current_sources})}\n\n"

                        current.append({"role": "tool", "tool_call_id": tc.id, "content": result_json})
                else:
                    text = msg.content or ""
                    if text:
                        yield f"data: {json.dumps({'type': 'text', 'text': text})}\n\n"

                    # Grounding check on final response
                    grounding_result = _compute_grounding_score(text, tool_results_raw)
                    grounding_score = grounding_result["score"] if grounding_result["checked"] > 0 else None

                    yield f"data: {json.dumps({'type': 'grounding', 'score': grounding_result['score'], 'checked': grounding_result['checked'], 'matched': grounding_result['matched']})}\n\n"

                    # Final sources event
                    final_sources = list(all_sources.values())
                    yield f"data: {json.dumps({'type': 'sources', 'sources': final_sources})}\n\n"

                    # Log final assistant message with grounding score
                    _log(session,
                         scenario=req.scenario,
                         session_id=req.session_id,
                         message_role="assistant",
                         content=text,
                         sources_json=json.dumps(final_sources),
                         grounding_score=grounding_score,
                         tokens_used=response.usage.total_tokens if response.usage else None)

                    break

            yield f"data: {json.dumps({'type': 'done'})}\n\n"
        except Exception as exc:
            yield f"data: {json.dumps({'type': 'error', 'message': str(exc)})}\n\n"
            yield f"data: {json.dumps({'type': 'done'})}\n\n"

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


def execute_tool(name: str, args: dict, scenario: str, session: Session):
    if name == "get_dashboard_summary":
        return tool_get_dashboard_summary(scenario, session)
    if name == "get_aum_details":
        return tool_get_aum_details(scenario, session)
    if name == "get_client_insights":
        return tool_get_client_insights(scenario, session)
    if name == "get_revenue_summary":
        return tool_get_revenue_summary(scenario, session)
    if name == "get_net_flows":
        return tool_get_net_flows(scenario, session)
    if name == "search_families":
        return tool_search_families(scenario, session, args.get("query", ""))
    if name == "get_family_portfolio":
        return tool_get_family_portfolio(scenario, session, args.get("family_slug", ""))
    if name == "get_scheme_details":
        return tool_get_scheme_details(session, args.get("query", ""))
    if name == "get_top_holdings":
        return tool_get_top_holdings(scenario, session, int(args.get("n", 10)))
    return {"error": f"Unknown tool: {name}"}
