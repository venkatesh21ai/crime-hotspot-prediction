from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app.main import app


@pytest.fixture(scope="module")
def client():
    model_path = Path("artifacts/models/hotspot_model.joblib")
    data_path = Path("data/processed/crime_incidents_processed.csv")
    if not model_path.exists() or not data_path.exists():
        pytest.skip("Artifacts not available. Run setup.ps1 or docker build first.")

    with TestClient(app) as c:
        yield c


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
