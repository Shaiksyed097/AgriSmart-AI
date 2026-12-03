"""In-process smoke test for the AgriSmart FastAPI endpoints."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["model_loaded"] is True
    assert data["num_classes"] == 22

def test_predict():
    payload = {
        "N": 90, "P": 42, "K": 43,
        "temperature": 20.88, "humidity": 82,
        "ph": 6.5, "rainfall": 202.93,
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["status"] == "success"
    assert data["recommended_crop"]
    assert len(data["top_3_recommendations"]) == 3
    assert 0 <= data["confidence"] <= 1

def test_invalid_input_rejected():
    payload = {
        "N": -1, "P": 42, "K": 43,
        "temperature": 20.88, "humidity": 82,
        "ph": 6.5, "rainfall": 202.93,
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 422

if __name__ == "__main__":
    for test in (test_health, test_predict, test_invalid_input_rejected):
        test()
        print(f"PASS: {test.__name__}")
