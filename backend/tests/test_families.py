"""GET /api/families/{scenario} and /api/families/{scenario}/{family_id}"""
import pytest
from tests.conftest import SCENARIOS

SCENARIO_FAMILY_COUNTS = {
    "boutique": 10,
    "ultra_hni": 1,
    "growth_story": 6,
    "stressed": 6,
}


@pytest.mark.parametrize("scenario,count", SCENARIO_FAMILY_COUNTS.items())
def test_list_families_count(client, scenario, count):
    r = client.get(f"/api/families/{scenario}")
    assert r.status_code == 200
    assert len(r.json()) == count


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_list_families_sorted_by_aum_desc(client, scenario):
    families = client.get(f"/api/families/{scenario}").json()
    aums = [f["total_aum"] for f in families]
    assert aums == sorted(aums, reverse=True)


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_list_families_fields(client, scenario):
    families = client.get(f"/api/families/{scenario}").json()
    for f in families:
        assert "id" in f
        assert "name" in f
        assert "advisor" in f
        assert "risk_profile" in f
        assert "total_aum" in f
        assert f["risk_profile"] in ("conservative", "moderate", "aggressive")


def test_family_detail_boutique_mehta(client):
    r = client.get("/api/families/boutique/mehta")
    assert r.status_code == 200
    data = r.json()
    assert data["family"]["name"] == "Mehta Family"
    assert len(data["holdings"]) > 0
    assert data["summary"]["total_current"] > 0


def test_family_detail_shape(client):
    data = client.get("/api/families/boutique/mehta").json()
    for key in ("family", "individuals", "legal_entities",
                "holdings", "relationships", "summary"):
        assert key in data


def test_family_detail_summary_fields(client):
    summary = client.get("/api/families/boutique/mehta").json()["summary"]
    for key in ("total_invested", "total_current", "unrealized_gain",
                "unrealized_pct", "sip_count"):
        assert key in summary


def test_family_detail_holdings_enriched(client):
    holdings = client.get("/api/families/boutique/mehta").json()["holdings"]
    for h in holdings:
        assert "scheme_name" in h
        assert "scheme_category" in h
        assert "nav" in h
        assert h["current_value"] > 0


def test_family_detail_ultra_hni_has_legal_entities(client):
    data = client.get("/api/families/ultra_hni/oberoi").json()
    assert len(data["legal_entities"]) > 0


def test_family_detail_ultra_hni_has_relationships(client):
    data = client.get("/api/families/ultra_hni/oberoi").json()
    assert len(data["relationships"]) > 0


def test_family_detail_not_found_returns_404(client):
    r = client.get("/api/families/boutique/nonexistent")
    assert r.status_code == 404


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_all_families_have_detail(client, scenario):
    families = client.get(f"/api/families/{scenario}").json()
    for f in families:
        slug = f["id"].replace(f"{scenario}_", "")
        r = client.get(f"/api/families/{scenario}/{slug}")
        assert r.status_code == 200, f"Detail failed for {f['id']}"
