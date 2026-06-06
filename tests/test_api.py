from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json().get("status") == "ok"


def test_extract():
    r = client.post("/extract", files={"file": ("test.jpg", b"fakeimagebytes")}, data={"document_type": "omang"})
    assert r.status_code == 200
    j = r.json()
    assert "entities" in j
    assert j["document_id"].startswith("extract_")
