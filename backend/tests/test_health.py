from fastapi.testclient import TestClient


def test_health_check(client: TestClient) -> None:
    """Verify the /health endpoint returns ok."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
