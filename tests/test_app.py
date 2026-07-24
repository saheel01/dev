def test_healthz(client):
    r = client.get("/healthz")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"


def test_index_loads(client):
    r = client.get("/")
    assert r.status_code == 200
    assert b"Bootcamp Guestbook" in r.data


def test_add_and_list_entry(client):
    r = client.post(
        "/entries",
        data={"name": "Ada", "message": "Hello tiers"},
        follow_redirects=True,
    )
    assert r.status_code == 200
    data = client.get("/api/entries").get_json()
    assert any(e["name"] == "Ada" and e["message"] == "Hello tiers" for e in data)


def test_blank_entry_is_rejected(client):
    client.post("/entries", data={"name": "", "message": ""}, follow_redirects=True)
    assert client.get("/api/entries").get_json() == []
