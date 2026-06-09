"""
AI chat endpoint — streaming SSE with tool-use loop.
Tools query the database directly; no HTTP round-trips.
"""
import json
import os
from collections import defaultdict
from typing import AsyncGenerator

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from openai import AsyncOpenAI
from pydantic import BaseModel
from sqlmodel import Session, select

from app.db.session import get_session
from app.models.metrics import MonthlyMetric
from app.models.nodes import Family, Holding, Individual, LegalEntity, MFScheme

router = APIRouter()

# ─── Request schema ─────────────────────────────────────────────────────────

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: list[ChatMessage]
    scenario: str = "boutique"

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
You are speaking to senior leadership and wealth advisors. Use a professional, confident tone.\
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
]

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
        "advisor": family.advisor,
        "risk_profile": family.risk_profile,
        "total_aum": f"₹{curr:.1f} Cr",
        "total_invested": f"₹{inv:.1f} Cr",
        "unrealized_gain": f"₹{curr - inv:.1f} Cr ({(curr-inv)/inv*100:.1f}%)" if inv else "N/A",
        "avg_xirr": f"{xirr:.1f}%",
        "active_sips": sum(1 for h in holdings if h.sip_amount > 0),
        "holdings": [
            {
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
            "scheme": schemes[sid].short_name if sid in schemes else sid,
            "amc": schemes[sid].amc if sid in schemes else "",
            "aum": f"₹{val:.1f} Cr",
            "one_year_return": f"{schemes[sid].one_year_return}%" if sid in schemes else "",
        }
        for i, (sid, val) in enumerate(top)
    ]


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

    async def stream() -> AsyncGenerator[str, None]:
        try:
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
                        yield f"data: {json.dumps({'type': 'tool_end', 'toolName': tc.function.name})}\n\n"
                        current.append({"role": "tool", "tool_call_id": tc.id, "content": json.dumps(result)})
                else:
                    text = msg.content or ""
                    if text:
                        yield f"data: {json.dumps({'type': 'text', 'text': text})}\n\n"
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
