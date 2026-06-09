"""GET /api/scenarios — scenario registry"""


def test_list_scenarios_returns_four(client):
    r = client.get("/api/scenarios/")
    assert r.status_code == 200
    data = r.json()
    assert len(data) == 4


def test_scenario_fields(client):
    data = client.get("/api/scenarios/").json()
    for s in data:
        assert "id" in s
        assert "label" in s
        assert "total_aum" in s
        assert "total_families" in s
        assert "highlight" in s


def test_scenario_ids(client):
    ids = {s["id"] for s in client.get("/api/scenarios/").json()}
    assert ids == {"boutique", "ultra_hni", "growth_story", "stressed"}


def test_scenarios_ordered_by_sort_order(client):
    data = client.get("/api/scenarios/").json()
    orders = [s["sort_order"] for s in data]
    assert orders == sorted(orders)
