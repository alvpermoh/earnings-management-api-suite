import os
import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from rapidapi_core.security import verify_rapidapi_secret
from rapidapi_core.errors import add_defensive_error_handling

def test_verify_rapidapi_secret_dev():
    # In dev (default), it should return True regardless of header
    if os.getenv("ENVIRONMENT") == "production":
        pytest.skip("Skipping dev test in production environment")
    assert verify_rapidapi_secret(None) is True
    assert verify_rapidapi_secret("wrong_secret") is True

def test_verify_rapidapi_secret_production(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.setenv("RAPIDAPI_PROXY_SECRET", "prod_secret")
    
    # Missing header
    with pytest.raises(HTTPException) as excinfo:
        verify_rapidapi_secret(None)
    assert excinfo.value.status_code == 403
    
    # Wrong header
    with pytest.raises(HTTPException) as excinfo:
        verify_rapidapi_secret("wrong")
    assert excinfo.value.status_code == 403
    
    # Correct header
    assert verify_rapidapi_secret("prod_secret") is True

def test_defensive_error_handling():
    app = FastAPI()
    add_defensive_error_handling(app)
    
    @app.get("/error")
    async def cause_error():
        raise ValueError("Something went wrong")
    
    client = TestClient(app)
    response = client.get("/error")
    
    assert response.status_code == 400
    assert response.json()["error"] == "An error occurred processing the request."
    assert "Something went wrong" in response.json()["details"]
