# Project Scaffolding Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Set up the root Docker Compose file and the core RapidAPI protection logic (security and defensive error handling), fully containerized.

**Architecture:** Containerized microservices architecture with a shared core library for security and error handling.

**Tech Stack:** FastAPI, Docker Compose, Pydantic, Starlette, Locust.

---

### Task 1: Initialize Project Structure

**Files:**
- Create: `tests/locust/Dockerfile`
- Create: `tests/locust/locustfile.py`

- [ ] **Step 1: Create directories**

Run: `powershell -Command "New-Item -ItemType Directory -Force -Path apis/scraper, apis/pii_masker, apis/sentiment, apis/user_agent, apis/tts, tests/locust, core/rapidapi_core"`
Expected: Directories created.

- [ ] **Step 2: Create Locust Dockerfile**

```dockerfile
# tests/locust/Dockerfile
FROM python:3.11-slim
RUN pip install locust
WORKDIR /mnt/locust
```

- [ ] **Step 3: Create initial Locustfile**

```python
# tests/locust/locustfile.py
from locust import HttpUser, task, between

class APIUser(HttpUser):
    wait_time = between(1, 2)
    @task
    def hello_world(self):
        pass
```

### Task 2: Core Package Configuration

**Files:**
- Modify: `core/setup.py`
- Modify: `core/rapidapi_core/__init__.py`

- [ ] **Step 1: Update core/setup.py**

```python
# core/setup.py
from setuptools import setup, find_packages

setup(
    name="rapidapi_core",
    version="0.1.0",
    packages=find_packages(),
    install_requires=["fastapi", "starlette", "pydantic"],
)
```

- [ ] **Step 2: Ensure core/rapidapi_core/__init__.py is empty**

Run: `echo "" > core/rapidapi_core/__init__.py`

### Task 3: Security & Error Handling

**Files:**
- Modify: `core/rapidapi_core/security.py`
- Modify: `core/rapidapi_core/errors.py`

- [ ] **Step 1: Implement Security**

```python
# core/rapidapi_core/security.py
from fastapi import Header, HTTPException
import os

RAPIDAPI_PROXY_SECRET = os.getenv("RAPIDAPI_PROXY_SECRET", "dev_secret")

def verify_rapidapi_secret(x_rapidapi_proxy_secret: str = Header(default=None)):
    if os.getenv("ENVIRONMENT") == "production":
        if not x_rapidapi_proxy_secret or x_rapidapi_proxy_secret != RAPIDAPI_PROXY_SECRET:
            raise HTTPException(status_code=403, detail="Invalid or missing RapidAPI Proxy Secret")
    return True
```

- [ ] **Step 2: Implement Error Handling**

```python
# core/rapidapi_core/errors.py
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import logging

logger = logging.getLogger("rapidapi_core")

def add_defensive_error_handling(app: FastAPI):
    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        logger.error(f"Caught unhandled exception: {exc}")
        return JSONResponse(
            status_code=400,
            content={"error": "An error occurred processing the request.", "details": str(exc)},
        )
```

### Task 4: Root Orchestration

**Files:**
- Modify: `docker-compose.yml`

- [ ] **Step 1: Update docker-compose.yml**

```yaml
# docker-compose.yml
version: '3.8'
services:
  scraper:
    build:
      context: .
      dockerfile: apis/scraper/Dockerfile
    ports: ["8001:80"]
    environment:
      - ENVIRONMENT=development
  pii_masker:
    build:
      context: .
      dockerfile: apis/pii_masker/Dockerfile
    ports: ["8002:80"]
  sentiment:
    build:
      context: .
      dockerfile: apis/sentiment/Dockerfile
    ports: ["8003:80"]
  user_agent:
    build:
      context: .
      dockerfile: apis/user_agent/Dockerfile
    ports: ["8004:80"]
  tts:
    build:
      context: .
      dockerfile: apis/tts/Dockerfile
    ports: ["8005:80"]
  locust:
    build:
      context: .
      dockerfile: tests/locust/Dockerfile
    ports: ["8089:8089"]
    volumes:
      - ./tests/locust:/mnt/locust
    command: -f /mnt/locust/locustfile.py --host http://scraper
```

### Task 5: Verification

- [ ] **Step 1: Verify directories exist**

Run: `ls -d apis/scraper apis/pii_masker apis/sentiment apis/user_agent apis/tts tests/locust core/rapidapi_core`
Expected: List of directories.

- [ ] **Step 2: Verify files exist and have correct content**

Run: `cat docker-compose.yml core/setup.py core/rapidapi_core/security.py core/rapidapi_core/errors.py tests/locust/Dockerfile tests/locust/locustfile.py`
Expected: Correct content displayed.
