"""Tests for the Events API."""
import pytest
import pytest_asyncio
import httpx
from pathlib import Path
import os

# Use a test database
os.environ["TESTING"] = "1"

from src.app import app
from src import database


@pytest.fixture(autouse=True)
def setup_test_db(tmp_path):
    """Use a temporary database for each test."""
    test_db = tmp_path / "test_events.db"
    database.DB_PATH = test_db
    database.init_db()
    yield
    if test_db.exists():
        test_db.unlink()


@pytest_asyncio.fixture
async def client():
    """Async test client fixture using httpx ASGITransport."""
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac


@pytest.mark.asyncio
async def test_health_check(client):
    """Test health endpoint."""
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


@pytest.mark.asyncio
async def test_create_event(client):
    """Test creating an event."""
    response = await client.post("/events", json={"payload": {"test": "data"}})
    assert response.status_code == 201
    data = response.json()
    assert "event_id" in data
    assert "timestamp" in data
    assert data["payload"] == {"test": "data"}


@pytest.mark.asyncio
async def test_get_event(client):
    """Test retrieving an event."""
    # Create an event first
    create_response = await client.post("/events", json={"payload": {"key": "value"}})
    event_id = create_response.json()["event_id"]

    # Retrieve it
    get_response = await client.get(f"/events/{event_id}")
    assert get_response.status_code == 200
    assert get_response.json()["event_id"] == event_id


@pytest.mark.asyncio
async def test_get_event_not_found(client):
    """Test 404 for non-existent event."""
    response = await client.get("/events/nonexistent-id")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_idempotency_key(client):
    """Test idempotency key support."""
    headers = {"Idempotency-Key": "test-key-123"}
    payload = {"payload": {"idempotent": "test"}}

    # First request
    response1 = await client.post("/events", json=payload, headers=headers)
    assert response1.status_code == 201

    # Second request with same key should return same response
    response2 = await client.post("/events", json=payload, headers=headers)
    assert response2.status_code == 201
    assert response2.json()["event_id"] == response1.json()["event_id"]
