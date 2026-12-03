from app.locations import TREE, closeness


def test_tree_lookup_and_path():
    node = TREE.find("ashanti", "KUMASI", "Adum")
    assert node.level == "area"
    assert node.path() == ["Ashanti", "Kumasi", "Adum"]
    assert TREE.find("Ashanti", "Tamale") is None
    assert len(TREE.children) == 16


def test_closeness():
    me = ("Greater Accra", "Accra", "Osu")
    assert closeness(me, me) == 3
    assert closeness(me, ("Greater Accra", "Accra", None)) == 2
    assert closeness(me, ("Greater Accra", "Tema", "Osu")) == 1
    assert closeness(me, ("Ashanti", "Accra", "Osu")) == 0


def test_endpoint_is_public(client):
    r = client.get("/api/locations")
    assert r.status_code == 200
    assert r.get_json()["name"] == "Ghana"


def test_nearest_area_sorts_first_and_area_clears(client, make_donor, make_hospital, post_request):
    donor = make_donor(area="Osu")
    far = make_hospital(email="a@test.com", city="Tema")
    town = make_hospital(email="b@test.com", city="Accra")
    near = make_hospital(email="c@test.com", city="Accra", area="Osu")
    ids = [post_request(h, urgency=u)["id"] for h, u in ((near, "normal"), (town, "critical"), (far, "critical"))]
    rows = client.get("/api/donors/requests", headers=donor).get_json()
    assert [r["id"] for r in rows] == ids
    r = client.put("/api/donors/me", headers=donor, json={"city": "Tema"})
    assert r.get_json()["area"] is None
