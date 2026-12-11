"""Tests for the /ready endpoint."""


def test_ready(client):
    """Readiness endpoint should return 200 if PostgreSQL is reachable, 503 otherwise."""
    response = client.get("/ready")
    data = response.json()
    if response.status_code == 200:
        assert data["status"] == "ready"
        assert data["dependencies"]["postgresql"] == "reachable"
    elif response.status_code == 503:
        assert data["detail"]["error"] == "database_unavailable"
    else:
        raise AssertionError(f"Unexpected status code: {response.status_code}")
