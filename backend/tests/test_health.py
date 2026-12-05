"""
First test: the /health endpoint responds.

TestClient sends fake HTTP requests straight to the app, so no server
needs to be running.
"""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_returns_ok():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
