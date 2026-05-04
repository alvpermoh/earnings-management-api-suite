from fastapi.testclient import TestClient
from apis.tts.main import app

client = TestClient(app)

def test_tts_endpoint():
    response = client.post("/synthesize", json={"text": "Hello world", "lang": "en"})
    assert response.status_code == 200
    assert "audio_base64" in response.json()
