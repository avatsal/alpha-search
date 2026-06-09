"""GET /api/analytics/{scenario}/*"""
import pytest
from tests.conftest import SCENARIOS


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_aum_by_category(client, scenario):
    r = client.get(f"/api/analytics/{scenario}/aum-by-category")
    assert r.status_code == 200
    data = r.json()
    assert len(data) > 0
    for item in data:
        assert "category" in item
        assert "value" in item
        assert "pct" in item


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_aum_by_amc(client, scenario):
    r = client.get(f"/api/analytics/{scenario}/aum-by-amc")
    assert r.status_code == 200
    data = r.json()
    assert len(data) > 0
    for item in data:
        assert "amc" in item
        assert "value" in item


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_top_schemes_default_5(client, scenario):
    r = client.get(f"/api/analytics/{scenario}/top-schemes")
    assert r.status_code == 200
    data = r.json()
    assert len(data) <= 5


def test_top_schemes_custom_n(client):
    r = client.get("/api/analytics/boutique/top-schemes?n=10")
    assert r.status_code == 200
    assert len(r.json()) <= 10


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_revenue_by_advisor(client, scenario):
    r = client.get(f"/api/analytics/{scenario}/revenue-by-advisor")
    assert r.status_code == 200
    data = r.json()
    assert len(data) > 0
    for item in data:
        assert "advisor" in item
        assert "revenue" in item


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_family_summaries(client, scenario):
    r = client.get(f"/api/analytics/{scenario}/family-summaries")
    assert r.status_code == 200
    data = r.json()
    assert len(data) > 0
    for item in data:
        assert "id" in item
        assert "total_aum" in item


def test_allocation_pcts_sum_to_100(client):
    alloc = client.get("/api/analytics/boutique/aum-by-category").json()
    total_pct = sum(item["pct"] for item in alloc)
    assert abs(total_pct - 100) < 1, f"Category pcts sum to {total_pct}, expected ~100"
