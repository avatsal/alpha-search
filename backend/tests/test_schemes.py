"""GET /api/schemes and /api/schemes/{scheme_id}"""


def test_list_schemes_returns_25(client):
    r = client.get("/api/schemes/")
    assert r.status_code == 200
    assert len(r.json()) == 25


def test_scheme_fields(client):
    schemes = client.get("/api/schemes/").json()
    for s in schemes:
        assert "id" in s
        assert "name" in s
        assert "amc" in s
        assert "category" in s
        assert "nav" in s
        assert "one_year_return" in s
        assert "advisory_fee_rate" in s


def test_scheme_categories_valid(client):
    valid = {"equity", "debt", "hybrid", "index", "elss", "liquid"}
    schemes = client.get("/api/schemes/").json()
    for s in schemes:
        assert s["category"] in valid, f"Unknown category: {s['category']}"


def test_get_scheme_by_id(client):
    r = client.get("/api/schemes/hdfc-flexi-cap")
    assert r.status_code == 200
    assert r.json()["amc"] == "HDFC AMC"


def test_get_scheme_not_found(client):
    r = client.get("/api/schemes/does-not-exist")
    assert r.status_code == 404


def test_scheme_nav_positive(client):
    schemes = client.get("/api/schemes/").json()
    for s in schemes:
        assert s["nav"] > 0, f"Scheme {s['id']} has non-positive NAV"
