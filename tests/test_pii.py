from fastapi.testclient import TestClient
from apis.pii_masker.main import app

client = TestClient(app)

def test_mask_endpoint():
    response = client.post("/mask", json={"text": "Contact me at test@example.com or use card 1234-5678-9012-3456."})
    assert response.status_code == 200
    res = response.json()
    assert "[EMAIL]" in res["masked"]
    assert "[CREDIT_CARD]" in res["masked"]
