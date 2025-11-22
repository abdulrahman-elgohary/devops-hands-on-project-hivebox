from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_temperature_endpoint_success():
    with patch("app.main.get_average_temperature_from_senseboxes", return_value=25.0):
        response = client.get("/temperature")

    assert response.status_code == 200
    data = response.json()
    assert data["average_temperature"] == 25.0
    assert data["unit"] == "°C"


def test_temperature_endpoint_no_data():
    def _raise():
        raise RuntimeError("No recent temperature measurements available")

    with patch("app.main.get_average_temperature_from_senseboxes", side_effect=_raise):
        response = client.get("/temperature")

    assert response.status_code == 503
    data = response.json()
    assert data["detail"] == "No recent temperature measurements available"