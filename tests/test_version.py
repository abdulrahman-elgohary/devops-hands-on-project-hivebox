from fastapi.testclient import TestClient

from app.main import app
from app.config import APP_VERSION

client = TestClient(app)


def test_version_endpoint_returns_correct_version():
    response = client.get("/version")
    assert response.status_code == 200
    data = response.json()
    assert data["version"] == APP_VERSION