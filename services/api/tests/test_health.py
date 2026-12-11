"""Tests for the /health endpoint."""


def test_health(client):
    """Health endpoint should return 200 with service info."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "circuitplan-api"
    assert "version" in data
    assert "environment" in data
