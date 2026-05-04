from fastapi.testclient import TestClient
from apis.user_agent.main import app

client = TestClient(app)

def test_ua_endpoint():
    response = client.get("/generate?browser=chrome")
    assert response.status_code == 200
    assert "user_agent" in response.json()
