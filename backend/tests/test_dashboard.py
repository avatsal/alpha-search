"""GET /api/dashboard/{scenario}"""
import pytest
from tests.conftest import SCENARIOS


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_dashboard_status_200(client, scenario):
    r = client.get(f"/api/dashboard/{scenario}")
    assert r.status_code == 200


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_dashboard_shape(client, scenario):
    data = client.get(f"/api/dashboard/{scenario}").json()
    for key in ("totals", "monthly_metrics", "allocation_by_category",
                "amc_distribution", "top_families", "top_schemes"):
        assert key in data, f"Missing key '{key}' in {scenario} dashboard"


def test_dashboard_boutique_totals(client):
    totals = client.get("/api/dashboard/boutique").json()["totals"]
    assert totals["total_families"] == 10
    assert totals["total_holdings"] == 84
    assert totals["total_aum"] > 0


def test_dashboard_ultra_hni_high_aum(client):
    totals = client.get("/api/dashboard/ultra_hni").json()["totals"]
    # Ultra HNI AUM should be significantly higher than boutique
    boutique_aum = client.get("/api/dashboard/boutique").json()["totals"]["total_aum"]
    assert totals["total_aum"] > boutique_aum


def test_dashboard_monthly_metrics_count(client):
    metrics = client.get("/api/dashboard/boutique").json()["monthly_metrics"]
    assert len(metrics) == 12


def test_dashboard_monthly_metrics_fields(client):
    metrics = client.get("/api/dashboard/boutique").json()["monthly_metrics"]
    for m in metrics:
        assert "month" in m
        assert "aum" in m
        assert "net_flows" in m
        assert "revenue" in m


def test_dashboard_allocation_has_category_and_pct(client):
    alloc = client.get("/api/dashboard/boutique").json()["allocation_by_category"]
    assert len(alloc) > 0
    for item in alloc:
        assert "category" in item
        assert "pct" in item
        assert 0 <= item["pct"] <= 100


def test_dashboard_stressed_declining_aum(client):
    metrics = client.get("/api/dashboard/stressed").json()["monthly_metrics"]
    first_aum = metrics[0]["aum"]
    last_aum = metrics[-1]["aum"]
    assert last_aum < first_aum, "Stressed scenario should show declining AUM"


def test_dashboard_unknown_scenario_returns_empty_not_error(client):
    # Unknown scenario returns empty data (no 500)
    r = client.get("/api/dashboard/nonexistent")
    assert r.status_code == 200
