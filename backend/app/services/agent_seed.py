"""
Phase C: Pre-seed agent events and proposals for demo scenarios.
Called from seed_all() after families, holdings, and assets are committed.
"""
import json
from datetime import datetime, timezone

from sqlmodel import Session, select

from app.models.proposals import AgentEvent, Proposal, SuitabilityCheck


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _add_proposal(
    session: Session,
    proposal: Proposal,
    checks: list[tuple[str, bool, str]],
) -> None:
    passed = sum(1 for _, p, _ in checks if p)
    proposal.suitability_passed = all(p for _, p, _ in checks)
    proposal.suitability_score = f"{passed}/{len(checks)}"
    session.add(proposal)
    session.flush()
    for name, p, detail in checks:
        session.add(SuitabilityCheck(proposal_id=proposal.id, check_name=name, passed=p, detail=detail))


def seed_agent_data(session: Session) -> None:
    # Idempotent — skip if already seeded
    if session.exec(select(AgentEvent).limit(1)).first():
        return

    now = _now()

    # ── Boutique ──────────────────────────────────────────────────────────────
    for evt in [
        AgentEvent(
            created_at=now, scenario="boutique", agent_name="Advisory Agent",
            event_type="detection",
            title="Equity drift detected — Sharma Family: 72% vs 70% limit",
            description="Sharma Family portfolio is 2% over equity ceiling for moderate profile. Rebalancing proposal drafted.",
            severity="warning", family_id="boutique_sharma", family_name="Sharma Family",
        ),
        AgentEvent(
            created_at=now, scenario="boutique", agent_name="Advisory Agent",
            event_type="proposal_drafted",
            title="SIP step-up opportunity — Mehta Family",
            description="Mehta Family has surplus monthly cash flow. Increasing HDFC Mid Cap SIP by ₹25K/mo could improve 5-year wealth creation by ₹42 L.",
            severity="info", family_id="boutique_mehta", family_name="Mehta Family",
        ),
        AgentEvent(
            created_at=now, scenario="boutique", agent_name="Operations Agent",
            event_type="reconciliation",
            title="Reconciliation: 84 holdings — 0 exceptions",
            description="Daily CAMS/KFintech reconciliation complete. All 84 MF holdings matched with zero discrepancies.",
            severity="info",
        ),
        AgentEvent(
            created_at=now, scenario="boutique", agent_name="Operations Agent",
            event_type="alert",
            title="FD maturing in 42 days — HDFC Bank, ₹1.50 Cr",
            description="Mehta Family FD (₹1.50 Cr, 7.2% p.a.) with HDFC Bank matures in 42 days. Renewal instructions required.",
            severity="warning", family_id="boutique_mehta", family_name="Mehta Family",
        ),
        AgentEvent(
            created_at=now, scenario="boutique", agent_name="Compliance Agent",
            event_type="alert",
            title="Periodic compliance check complete",
            description="All KYC documents valid. No AML flags. FATCA confirmed for 10 boutique families.",
            severity="info",
        ),
    ]:
        session.add(evt)

    _add_proposal(session, Proposal(
        created_at=now, scenario="boutique",
        family_id="boutique_sharma", family_name="Sharma Family",
        agent_name="Advisory Agent", proposal_type="rebalance",
        title="Rebalance: Reduce Equity Drift — Sharma Family",
        rationale="Sharma Family equity exposure has drifted to 72% against a moderate profile ceiling of 70%. Market valuations are elevated (Nifty P/E 22x), making this an appropriate time to trim and redeploy into short-duration debt.",
        evidence=json.dumps([
            {"ref": "Portfolio Analytics", "detail": "Current equity allocation: 72% (limit: 70%)"},
            {"ref": "Risk Profile", "detail": "Moderate — equity ceiling 70%"},
            {"ref": "Market Conditions", "detail": "Nifty P/E at 22x trailing — elevated vs 10Y avg of 19x"},
        ]),
        before_allocation=json.dumps({"equity": 72.0, "debt": 18.0, "hybrid": 10.0}),
        after_allocation=json.dumps({"equity": 65.0, "debt": 25.0, "hybrid": 10.0}),
        estimated_impact="Reduce equity exposure from 72% to 65%. Est. transition cost ~0.15% (~₹3.6 L on ₹24 Cr base).",
        status="pending",
    ), [
        ("Risk Profile Match", True, "Proposed equity 65% within moderate limit of 70%"),
        ("Concentration Limit", True, "No single asset class exceeds 80% of portfolio"),
        ("Whitelist Check", True, "HDFC Short Duration Fund on approved shelf"),
        ("Minimum Holding Period", True, "All units beyond 1-year exit load window"),
    ])

    _add_proposal(session, Proposal(
        created_at=now, scenario="boutique",
        family_id="boutique_mehta", family_name="Mehta Family",
        agent_name="Advisory Agent", proposal_type="sip_step_up",
        title="SIP Step-up: Increase HDFC Mid Cap Opportunities by ₹25K/mo",
        rationale="Mehta Family monthly surplus has increased following business income growth. Increasing SIP captures rupee cost averaging benefit in mid-cap, aligned with 7-year wealth creation goal.",
        evidence=json.dumps([
            {"ref": "Cash Flow Analysis", "detail": "Monthly surplus: ₹1.8 L/mo (up from ₹1.2 L last year)"},
            {"ref": "Goal Tracker", "detail": "Retirement goal (₹8 Cr, 2031): currently 52% funded"},
            {"ref": "Scheme Performance", "detail": "HDFC Mid Cap Opportunities: 3Y XIRR 18.4%, cat avg 15.2%"},
        ]),
        before_allocation=json.dumps({"equity": 55.0, "debt": 30.0, "hybrid": 15.0}),
        after_allocation=json.dumps({"equity": 60.0, "debt": 25.0, "hybrid": 15.0}),
        estimated_impact="₹25K/mo at 14% CAGR over 7 years adds ₹42 L. Brings retirement goal on-track by 2031.",
        status="pending",
    ), [
        ("Risk Profile Match", True, "Proposed equity 60% within moderate limit of 70%"),
        ("Concentration Limit", True, "HDFC Mid Cap weight at 18% — within 25% limit"),
        ("Whitelist Check", True, "HDFC Mid Cap Opportunities on approved shelf"),
        ("Minimum Holding Period", True, "SIP — no exit load concern"),
    ])

    # ── Ultra HNI ─────────────────────────────────────────────────────────────
    for evt in [
        AgentEvent(
            created_at=now, scenario="ultra_hni", agent_name="Advisory Agent",
            event_type="detection",
            title="Estate readiness review — Oberoi Family",
            description="Oberoi Family estate score 68/100. Will not registered; two insurance policies missing nominees.",
            severity="warning", family_id="ultra_hni_oberoi", family_name="Oberoi Family",
        ),
        AgentEvent(
            created_at=now, scenario="ultra_hni", agent_name="Compliance Agent",
            event_type="alert",
            title="Trust deed review pending — Oberoi Family Office Trust",
            description="Trust deed last reviewed 3 years ago. Annual review required per SEBI Family Office guidelines.",
            severity="warning", family_id="ultra_hni_oberoi", family_name="Oberoi Family",
        ),
        AgentEvent(
            created_at=now, scenario="ultra_hni", agent_name="Operations Agent",
            event_type="reconciliation",
            title="AIF distribution received — ₹2.4 Cr",
            description="Oberoi Family: IIFL Special Opportunities Fund distribution of ₹2.4 Cr credited. Capital account reconciled.",
            severity="info", family_id="ultra_hni_oberoi", family_name="Oberoi Family",
        ),
        AgentEvent(
            created_at=now, scenario="ultra_hni", agent_name="Advisory Agent",
            event_type="proposal_drafted",
            title="Rebalance opportunity — Reduce equity, add REIT allocation",
            description="Oberoi equity at 62% vs 50% IPS target. Adding REIT exposure (7%) diversifies yield.",
            severity="info", family_id="ultra_hni_oberoi", family_name="Oberoi Family",
        ),
        AgentEvent(
            created_at=now, scenario="ultra_hni", agent_name="Compliance Agent",
            event_type="alert",
            title="Periodic compliance check complete",
            description="KYC valid for all Oberoi members and entities. FEMA compliance confirmed.",
            severity="info",
        ),
    ]:
        session.add(evt)

    _add_proposal(session, Proposal(
        created_at=now, scenario="ultra_hni",
        family_id="ultra_hni_oberoi", family_name="Oberoi Family",
        agent_name="Advisory Agent", proposal_type="rebalance",
        title="Rebalance: Equity to Hybrid — Add REIT Allocation",
        rationale="Oberoi Family equity at 62% is above the 50% IPS target. Reducing equity and adding REITs provides yield diversification and an inflation hedge appropriate for a ₹120 Cr portfolio.",
        evidence=json.dumps([
            {"ref": "Portfolio Analytics", "detail": "Current equity: 62% (IPS target: 50%)"},
            {"ref": "REIT Market", "detail": "Mindspace REIT yield: 6.1%. Embassy Office Parks: 5.8%"},
            {"ref": "Trustees", "detail": "Family trustees requested equity ceiling at 55%"},
        ]),
        before_allocation=json.dumps({"equity": 62.0, "debt": 25.0, "hybrid": 13.0}),
        after_allocation=json.dumps({"equity": 52.0, "debt": 28.0, "hybrid": 20.0}),
        estimated_impact="Reduce equity from 62% to 52%. Add 7% REIT. Projected yield increase ~0.4% (~₹48 L p.a. on ₹120 Cr).",
        status="pending",
    ), [
        ("Risk Profile Match", True, "Proposed equity 52% within aggressive limit (family ceiling 55%)"),
        ("Concentration Limit", True, "No single asset class exceeds 80%"),
        ("Whitelist Check", True, "Mindspace REIT on approved alternate investment shelf"),
        ("Minimum Holding Period", True, "Units held > 2 years — LTCG applicable"),
    ])

    # ── Growth Story ──────────────────────────────────────────────────────────
    for evt in [
        AgentEvent(
            created_at=now, scenario="growth_story", agent_name="Advisory Agent",
            event_type="detection",
            title="Mid-cap allocation opportunity — Nair Family",
            description="Nair Family equity at 78% — all large-cap. Mid-cap allocation of 20% could improve 5Y return by ~200 bps.",
            severity="info", family_id="growth_story_nair", family_name="Nair Family",
        ),
        AgentEvent(
            created_at=now, scenario="growth_story", agent_name="Operations Agent",
            event_type="alert",
            title="SIP mandate renewal due — Reddy Family",
            description="Reddy Family HDFC Flexi Cap SIP mandate expires in 30 days. Fresh NACH mandate required.",
            severity="warning", family_id="growth_story_reddy", family_name="Reddy Family",
        ),
        AgentEvent(
            created_at=now, scenario="growth_story", agent_name="Insights Agent",
            event_type="detection",
            title="Portfolio outperforming benchmark — all 6 families",
            description="Average 1Y XIRR: 17.4% vs Nifty 500 TRI 14.2%. Alpha generated: 3.2%.",
            severity="info",
        ),
        AgentEvent(
            created_at=now, scenario="growth_story", agent_name="Operations Agent",
            event_type="reconciliation",
            title="Reconciliation: 47 holdings — 0 exceptions",
            description="Daily CAMS reconciliation complete for all growth_story families. Zero discrepancies.",
            severity="info",
        ),
        AgentEvent(
            created_at=now, scenario="growth_story", agent_name="Compliance Agent",
            event_type="alert",
            title="FATCA compliance filing due in 45 days",
            description="6 families flagged for FATCA refresh. Rao Family has US address — enhanced due diligence required.",
            severity="warning",
        ),
    ]:
        session.add(evt)

    # ── Stressed ──────────────────────────────────────────────────────────────
    for evt in [
        AgentEvent(
            created_at=now, scenario="stressed", agent_name="Compliance Agent",
            event_type="alert",
            title="KYC expiring in 21 days — Varma, Suresh",
            description="KYC for Suresh Varma expires in 21 days. Renewal required to maintain MF transaction eligibility.",
            severity="critical", family_id="stressed_varma", family_name="Varma Family",
        ),
        AgentEvent(
            created_at=now, scenario="stressed", agent_name="Compliance Agent",
            event_type="alert",
            title="KYC expiring in 35 days — Varma, Meena",
            description="KYC for Meena Varma expires in 35 days. Renewal recommended to avoid transaction halt.",
            severity="warning", family_id="stressed_varma", family_name="Varma Family",
        ),
        AgentEvent(
            created_at=now, scenario="stressed", agent_name="Advisory Agent",
            event_type="detection",
            title="Underperforming scheme flagged — Varma Family",
            description="Franklin India Flexi Cap 1Y return: 4.2% vs category avg 14.8%. Lagging by 1060 bps. Exit recommended.",
            severity="warning", family_id="stressed_varma", family_name="Varma Family",
        ),
        AgentEvent(
            created_at=now, scenario="stressed", agent_name="Operations Agent",
            event_type="alert",
            title="SIP bounce — HDFC Flexi Cap (Khanna Family)",
            description="Khanna Family SIP ₹15K/mo bounced due to insufficient funds. 2nd consecutive bounce. NACH at risk.",
            severity="critical", family_id="stressed_khanna", family_name="Khanna Family",
        ),
        AgentEvent(
            created_at=now, scenario="stressed", agent_name="Operations Agent",
            event_type="reconciliation",
            title="Reconciliation: 31 holdings — 2 exceptions",
            description="Pillai Family: 2 unit mismatches between CAMS and internal records. Held in quarantine pending review.",
            severity="warning", family_id="stressed_pillai", family_name="Pillai Family",
        ),
    ]:
        session.add(evt)

    _add_proposal(session, Proposal(
        created_at=now, scenario="stressed",
        family_id="stressed_varma", family_name="Varma Family",
        agent_name="Advisory Agent", proposal_type="switch",
        title="Switch: Exit Franklin Flexi Cap → Parag Parikh Flexi Cap",
        rationale="Franklin India Flexi Cap is underperforming its category by 1060 bps over 1 year. Parag Parikh Flexi Cap has delivered 18.2% 3Y XIRR vs Franklin's 12.1%. Switch preserves equity allocation while improving quality.",
        evidence=json.dumps([
            {"ref": "Scheme Performance", "detail": "Franklin India Flexi Cap 1Y: 4.2% vs cat avg 14.8%"},
            {"ref": "Peer Comparison", "detail": "Parag Parikh Flexi Cap 3Y XIRR: 18.2% vs Franklin 12.1%"},
            {"ref": "Holdings Analysis", "detail": "Varma Family: ₹3.8 Cr in Franklin (32% of equity portfolio)"},
        ]),
        before_allocation=json.dumps({"equity": 82.0, "debt": 8.0, "hybrid": 10.0}),
        after_allocation=json.dumps({"equity": 75.0, "debt": 15.0, "hybrid": 10.0}),
        estimated_impact="Switch ₹3.8 Cr from Franklin to Parag Parikh. Reduce equity drift from 82% to 75%. Est. 250-300 bps annual alpha improvement.",
        status="pending",
    ), [
        ("Risk Profile Match", False, "Proposed equity 75% exceeds conservative limit of 45% — profile review recommended"),
        ("Concentration Limit", True, "No single scheme exceeds 25% post-switch"),
        ("Whitelist Check", True, "Parag Parikh Flexi Cap on approved scheme list"),
        ("Minimum Holding Period", True, "Franklin units held > 1 year — no exit load"),
    ])

    session.commit()
    print("✅ Phase C: Agent events and proposals seeded.")
