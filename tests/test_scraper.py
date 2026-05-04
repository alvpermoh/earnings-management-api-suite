from fastapi.testclient import TestClient
from apis.scraper.main import app
import json

client = TestClient(app)

def test_scrape_endpoint():
    # In dev, verify_rapidapi_secret allows access without secret if ENV != production
    response = client.post("/scrape", json={"url": "https://www.google.com"})
    assert response.status_code == 200
    assert "markdown" in response.json()
