"""GET /api/metrics/{scenario}"""
import pytest
from tests.conftest import SCENARIOS


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_metrics_returns_12_months(client, scenario):
    r = client.get(f"/api/metrics/{scenario}")
    assert r.status_code == 200
    assert len(r.json()) == 12


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_metrics_fields(client, scenario):
    metrics = client.get(f"/api/metrics/{scenario}").json()
    for m in metrics:
        assert "month" in m
        assert "month_order" in m
        assert "aum" in m
        assert "net_flows" in m
        assert "revenue" in m
        assert "new_clients" in m


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_metrics_ordered(client, scenario):
    metrics = client.get(f"/api/metrics/{scenario}").json()
    orders = [m["month_order"] for m in metrics]
    assert orders == list(range(1, 13))


def test_metrics_stressed_has_negative_flows(client):
    metrics = client.get("/api/metrics/stressed").json()
    negative = [m for m in metrics if m["net_flows"] < 0]
    assert len(negative) > 0, "Stressed scenario should have negative net flows"


def test_metrics_growth_has_positive_flows(client):
    metrics = client.get("/api/metrics/growth_story").json()
    positive = [m for m in metrics if m["net_flows"] > 0]
    assert len(positive) > 0, "Growth scenario should have positive net flows"


def test_metrics_aum_positive_all_scenarios(client):
    for scenario in SCENARIOS:
        metrics = client.get(f"/api/metrics/{scenario}").json()
        for m in metrics:
            assert m["aum"] > 0
