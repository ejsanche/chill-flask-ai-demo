import pytest
from app import create_app

@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client

def test_affirmations_page_loads(client):
    res = client.get("/affirmations/")
    assert res.status_code == 200

def test_random_affirmation_returns_text(client):
    res  = client.get("/affirmations/random")
    data = res.get_json()
    assert res.status_code == 200
    assert "text" in data
    assert len(data["text"]) > 0

def test_all_affirmations_returns_list(client):
    res  = client.get("/affirmations/all")
    data = res.get_json()
    assert res.status_code == 200
    assert "affirmations" in data
    assert len(data["affirmations"]) > 0
