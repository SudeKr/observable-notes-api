from app import app

def test_health():
    r = app.test_client().get("/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"

def test_add_note():
    r = app.test_client().post("/notes", json={"text": "merhaba"})
    assert r.status_code == 201

def test_empty_note_rejected():
    r = app.test_client().post("/notes", json={"text": ""})
    assert r.status_code == 400