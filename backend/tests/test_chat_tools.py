"""
Agent tool function tests — called directly against the DB session,
no HTTP or real LLM calls needed.
"""
import pytest
from tests.conftest import SCENARIOS
from app.api.chat import (
    execute_tool,
    tool_get_dashboard_summary,
    tool_get_aum_details,
    tool_get_client_insights,
    tool_get_revenue_summary,
    tool_get_net_flows,
    tool_search_families,
    tool_get_family_portfolio,
    tool_get_scheme_details,
    tool_get_top_holdings,
)


# ── Dashboard summary ────────────────────────────────────────────────────────

@pytest.mark.parametrize("scenario", SCENARIOS)
def test_dashboard_summary_keys(db, scenario):
    result = tool_get_dashboard_summary(scenario, db)
    for key in ("total_aum", "total_families", "monthly_revenue", "net_flows_latest"):
        assert key in result


def test_dashboard_summary_boutique_aum(db):
    result = tool_get_dashboard_summary("boutique", db)
    assert "₹" in result["total_aum"]
    assert result["total_families"] == 10


# ── AUM details ──────────────────────────────────────────────────────────────

@pytest.mark.parametrize("scenario", SCENARIOS)
def test_aum_details_has_amc_and_category(db, scenario):
    result = tool_get_aum_details(scenario, db)
    assert len(result["by_amc"]) > 0
    assert len(result["by_category"]) > 0
    assert len(result["trend_12m"]) == 12


# ── Client insights ──────────────────────────────────────────────────────────

@pytest.mark.parametrize("scenario", SCENARIOS)
def test_client_insights_returns_top_5(db, scenario):
    result = tool_get_client_insights(scenario, db)
    assert len(result["top_5_by_aum"]) <= 5
    assert result["total_families"] > 0


# ── Revenue summary ──────────────────────────────────────────────────────────

@pytest.mark.parametrize("scenario", SCENARIOS)
def test_revenue_summary_has_advisor_breakdown(db, scenario):
    result = tool_get_revenue_summary(scenario, db)
    assert len(result["by_advisor"]) > 0
    assert len(result["monthly_12m"]) == 12


# ── Net flows ────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("scenario", SCENARIOS)
def test_net_flows_12_months(db, scenario):
    result = tool_get_net_flows(scenario, db)
    assert len(result["last_12_months"]) == 12


def test_stressed_net_flows_net_negative(db):
    result = tool_get_net_flows("stressed", db)
    net = float(result["net_12m"].replace("₹", "").replace(" Cr", ""))
    assert net < 0, "Stressed portfolio should have negative net 12m flows"


# ── Search families ──────────────────────────────────────────────────────────

def test_search_families_by_name(db):
    result = tool_search_families("boutique", db, "Mehta")
    assert isinstance(result, list)
    assert len(result) == 1
    assert result[0]["name"] == "Mehta Family"


def test_search_families_by_city(db):
    result = tool_search_families("boutique", db, "Mumbai")
    assert isinstance(result, list)
    assert len(result) > 0


def test_search_families_no_match(db):
    result = tool_search_families("boutique", db, "xyznotexist")
    assert isinstance(result, dict)
    assert "message" in result


# ── Family portfolio ─────────────────────────────────────────────────────────

def test_family_portfolio_mehta(db):
    result = tool_get_family_portfolio("boutique", db, "mehta")
    assert result["family"] == "Mehta Family"
    assert len(result["holdings"]) > 0
    assert "₹" in result["total_aum"]


def test_family_portfolio_not_found(db):
    result = tool_get_family_portfolio("boutique", db, "nonexistent")
    assert "error" in result


def test_family_portfolio_ultra_hni_oberoi(db):
    result = tool_get_family_portfolio("ultra_hni", db, "oberoi")
    assert result["family"] == "Oberoi Family"
    assert len(result["holdings"]) > 0


# ── Scheme details ───────────────────────────────────────────────────────────

def test_scheme_details_by_name(db):
    result = tool_get_scheme_details(db, "HDFC")
    assert isinstance(result, list)
    assert len(result) > 0
    assert any("HDFC" in s["amc"] for s in result)


def test_scheme_details_by_category(db):
    result = tool_get_scheme_details(db, "midcap")
    assert isinstance(result, list)
    assert len(result) > 0


def test_scheme_details_no_match(db):
    result = tool_get_scheme_details(db, "xyzunknownfund")
    assert result == []


# ── Top holdings ─────────────────────────────────────────────────────────────

def test_top_holdings_default_10(db):
    result = tool_get_top_holdings("boutique", db)
    assert len(result) <= 10
    assert result[0]["rank"] == 1


def test_top_holdings_ordered_by_aum(db):
    result = tool_get_top_holdings("boutique", db, n=5)
    aums = [float(h["aum"].replace("₹", "").replace(" Cr", "")) for h in result]
    assert aums == sorted(aums, reverse=True)


# ── execute_tool dispatcher ──────────────────────────────────────────────────

def test_execute_tool_unknown_returns_error(db):
    result = execute_tool("does_not_exist", {}, "boutique", db)
    assert "error" in result


@pytest.mark.parametrize("tool_name,args", [
    ("get_dashboard_summary", {}),
    ("get_aum_details", {}),
    ("get_client_insights", {}),
    ("get_revenue_summary", {}),
    ("get_net_flows", {}),
    ("get_top_holdings", {"n": 5}),
    ("search_families", {"query": "Mehta"}),
    ("get_family_portfolio", {"family_slug": "mehta"}),
    ("get_scheme_details", {"query": "HDFC"}),
])
def test_execute_tool_all_tools_return_data(db, tool_name, args):
    result = execute_tool(tool_name, args, "boutique", db)
    assert result is not None
    assert "error" not in result or tool_name == "get_family_portfolio"
