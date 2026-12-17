"""Uses in-memory SQLite, so the real database is never touched."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import config
from app.database import Base, get_db
from app.main import app

HEADERS = {"X-API-Key": "test-key"}
ASHA = {"name": "Asha", "email": "asha@example.com", "city": "Chennai"}


@pytest.fixture
def client(monkeypatch):
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False},
                           poolclass=StaticPool)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)

    def override():
        with Session() as db:
            yield db

    app.dependency_overrides[get_db] = override
    monkeypatch.setattr(config, "API_KEY", "test-key")
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_health(client):
    assert client.get("/health").status_code == 200


def test_no_or_wrong_key(client):
    assert client.get("/customers").status_code == 401
    assert client.get("/customers", headers={"X-API-Key": "bad"}).status_code == 401
    assert client.post("/customers", json=ASHA).status_code == 401
    assert client.put("/customers/1", json=ASHA).status_code == 401
    assert client.delete("/customers/1").status_code == 401


def test_crud(client):
    created = client.post("/customers", json=ASHA, headers=HEADERS)
    assert created.status_code == 201
    url = f"/customers/{created.json()['id']}"
    assert client.get(url, headers=HEADERS).status_code == 200
    updated = client.put(url, json={**ASHA, "city": "Madurai"}, headers=HEADERS)
    assert updated.json()["city"] == "Madurai"
    assert client.delete(url, headers=HEADERS).status_code == 204
    assert client.get(url, headers=HEADERS).status_code == 404


def test_404_and_409(client):
    assert client.get("/customers/999", headers=HEADERS).status_code == 404
    client.post("/customers", json=ASHA, headers=HEADERS)
    duplicate = {**ASHA, "email": "ASHA@example.com"}
    assert client.post("/customers", json=duplicate, headers=HEADERS).status_code == 409


def test_pagination_and_search(client):
    for i in range(12):
        client.post("/customers", json={"name": f"User {i}", "email": f"u{i}@example.com"},
                    headers=HEADERS)
    body = client.get("/customers?page=2&per_page=10", headers=HEADERS).json()
    assert (len(body["items"]), body["total"]) == (2, 12)
    assert client.get("/customers?name=user 1", headers=HEADERS).json()["total"] == 3
    assert client.get("/customers?name=%25", headers=HEADERS).json()["total"] == 0
