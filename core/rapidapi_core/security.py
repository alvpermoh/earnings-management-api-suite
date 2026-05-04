from fastapi import Header, HTTPException
import os

RAPIDAPI_PROXY_SECRET = os.getenv("RAPIDAPI_PROXY_SECRET", "dev_secret")

def verify_rapidapi_secret(x_rapidapi_proxy_secret: str = Header(default=None)):
    # In production, require the secret. In dev, allow fallback.
    if os.getenv("ENVIRONMENT") == "production":
        if not x_rapidapi_proxy_secret or x_rapidapi_proxy_secret != RAPIDAPI_PROXY_SECRET:
            raise HTTPException(status_code=403, detail="Invalid or missing RapidAPI Proxy Secret")
    return True
