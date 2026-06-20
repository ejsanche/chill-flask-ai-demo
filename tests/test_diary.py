import pytest
from app import create_app

@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client

def test_diary_page_loads(client):
    res = client.get("/diary/")
    assert res.status_code == 200

def test_save_entry(client):
    res = client.post("/diary/save",
        json={"mood": "calm", "content": "feeling good today"}
    )
    data = res.get_json()
    assert res.status_code == 201
    assert data["success"] is True
    assert data["entry"]["mood"] == "calm"

def test_save_entry_missing_fields(client):
    res = client.post("/diary/save", json={"mood": "calm"})
    assert res.status_code == 400

def test_get_entries(client):
    # save one first
    client.post("/diary/save",
        json={"mood": "happy", "content": "test entry"}
    )
    res  = client.get("/diary/entries")
    data = res.get_json()
    assert res.status_code == 200
    assert "entries" in data
    assert data["count"] >= 1
