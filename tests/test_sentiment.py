from fastapi.testclient import TestClient
from apis.sentiment.main import app

client = TestClient(app)

def test_sentiment_endpoint():
    response = client.post("/analyze", json={"headline": "Company earnings miss expectations, stock plunges."})
    assert response.status_code == 200
    assert response.json()["label"] == "bearish"
