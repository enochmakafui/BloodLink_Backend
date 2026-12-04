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


def test_region_and_city_must_be_in_ghana(client, make_donor):
    body = {"email": "x@test.com", "password": "password123", "full_name": "Ama", "phone": "0241234567",
            "blood_type": "O+", "region": "Lagos", "city": "Ikeja"}
    assert client.post("/api/auth/register/donor", json=body).status_code == 400
    body.update(region="Ashanti", city="Tamale")  # real town, wrong region
    assert client.post("/api/auth/register/donor", json=body).status_code == 400
    donor = make_donor(region="greater accra region", city=" tema ")
    me = client.get("/api/donors/me", headers=donor).get_json()
    assert (me["region"], me["city"]) == ("Greater Accra", "Tema")
    assert client.put("/api/donors/me", headers=donor, json={"region": "Ashanti"}).status_code == 400
    r = client.put("/api/donors/me", headers=donor, json={"region": "Ashanti", "city": "kumasi"})
    assert r.get_json()["city"] == "Kumasi"


def test_hospital_update_is_validated(client, make_hospital):
    h = make_hospital()
    assert client.put("/api/hospitals/me", headers=h, json={"city": "London"}).status_code == 400
