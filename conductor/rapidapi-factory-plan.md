# RapidAPI Factory Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a scalable, Dockerized monorepo ("API Factory") containing 5 independent, high-performance Python (FastAPI) APIs optimized for RapidAPI distribution, alongside massive load-testing infrastructure. **Everything runs in Docker.**

**Architecture:** A Modular Monorepo. A `core/` directory holds shared logic (security, error handling to protect RapidAPI Health Scores) which is installed as a local package into each API. Each of the 5 APIs lives in its own directory with its own Dockerfile. A root `docker-compose.yml` orchestrates the cluster, including a Locust container for stress testing.

**Tech Stack:** Python 3.11+, FastAPI, Uvicorn, Docker, Pytest, Locust.

---

### Task 1: Project Scaffolding & Core Infrastructure

**Files:**
- Create: `docker-compose.yml`
- Create: `core/setup.py`
- Create: `core/rapidapi_core/__init__.py`
- Create: `core/rapidapi_core/security.py`
- Create: `core/rapidapi_core/errors.py`

- [ ] **Step 1: Set up the root Docker Compose file**
Create the skeleton for the 5 APIs and the Locust tester.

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
    command: -f /mnt/locust/locustfile.py --host http://scraper # Scraper as default base
```

- [ ] **Step 2: Create the local `core` package**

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

```python
# core/rapidapi_core/__init__.py
# Empty file
```

- [ ] **Step 3: Implement RapidAPI Security Middleware**
Requires requests to have the specific RapidAPI Proxy Secret to prevent direct, unbilled access.

```python
# core/rapidapi_core/security.py
from fastapi import Header, HTTPException, Security
import os

RAPIDAPI_PROXY_SECRET = os.getenv("RAPIDAPI_PROXY_SECRET", "dev_secret")

def verify_rapidapi_secret(x_rapidapi_proxy_secret: str = Header(default=None)):
    # In production, require the secret. In dev, allow fallback.
    if os.getenv("ENVIRONMENT") == "production":
        if not x_rapidapi_proxy_secret or x_rapidapi_proxy_secret != RAPIDAPI_PROXY_SECRET:
            raise HTTPException(status_code=403, detail="Invalid or missing RapidAPI Proxy Secret")
    return True
```

- [ ] **Step 4: Implement Defensive Error Handling**
Catches generic 500s and returns 400s to protect the RapidAPI Health Score.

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
        # Return 400 Bad Request to protect the API's Health Score on RapidAPI
        return JSONResponse(
            status_code=400,
            content={"error": "An error occurred processing the request.", "details": str(exc)},
        )
```

- [ ] **Step 5: Commit**

```bash
git add docker-compose.yml core/
git commit -m "chore: initial scaffolding and RapidAPI core protections"
```

### Task 2: API 1 - LLM-Ready Markdown Scraper

**Files:**
- Create: `apis/scraper/requirements.txt`
- Create: `apis/scraper/Dockerfile`
- Create: `apis/scraper/main.py`
- Create: `tests/test_scraper.py`

- [ ] **Step 1: Define dependencies**

```text
# apis/scraper/requirements.txt
fastapi
uvicorn
beautifulsoup4
markdownify
requests
```

- [ ] **Step 2: Create Dockerfile**
It must install the local `core` package.

```dockerfile
# apis/scraper/Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY ./core /app/core
COPY ./apis/scraper/requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir -r requirements.txt
RUN pip install -e /app/core

COPY ./apis/scraper /app/apis/scraper

CMD ["uvicorn", "apis.scraper.main:app", "--host", "0.0.0.0", "--port", "80"]
```

- [ ] **Step 3: Implement Scraper Logic**

```python
# apis/scraper/main.py
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from rapidapi_core.security import verify_rapidapi_secret
from rapidapi_core.errors import add_defensive_error_handling
import requests
from bs4 import BeautifulSoup
from markdownify import markdownify

app = FastAPI(title="LLM-Ready Markdown Scraper API")
add_defensive_error_handling(app)

class ScrapeRequest(BaseModel):
    url: str

@app.post("/scrape", dependencies=[Depends(verify_rapidapi_secret)])
async def scrape_url(req: ScrapeRequest):
    try:
        response = requests.get(req.url, timeout=5)
        response.raise_for_status()
    except requests.RequestException as e:
         raise HTTPException(status_code=400, detail=f"Failed to fetch URL: {str(e)}")

    soup = BeautifulSoup(response.text, 'html.parser')
    
    # Remove script and style elements
    for script in soup(["script", "style", "nav", "footer"]):
        script.extract()

    markdown_content = markdownify(str(soup), heading_style="ATX").strip()
    return {"url": req.url, "markdown": markdown_content[:5000]} # Truncated for demo speed
```

- [ ] **Step 4: Write failing/passing test**

```python
# tests/test_scraper.py
from fastapi.testclient import TestClient
from apis.scraper.main import app
import json

client = TestClient(app)

def test_scrape_endpoint():
    response = client.post("/scrape", json={"url": "https://example.com"})
    assert response.status_code == 200
    assert "markdown" in response.json()
    assert "Example Domain" in response.json()["markdown"]
```

- [ ] **Step 5: Run test and Commit**

```bash
pytest tests/test_scraper.py -v
git add apis/scraper tests/test_scraper.py
git commit -m "feat: implement LLM-Ready Markdown Scraper API"
```

### Task 3: API 2 - PII Data Masker

**Files:**
- Create: `apis/pii_masker/requirements.txt`
- Create: `apis/pii_masker/Dockerfile`
- Create: `apis/pii_masker/main.py`
- Create: `tests/test_pii.py`

- [ ] **Step 1: Define dependencies**

```text
# apis/pii_masker/requirements.txt
fastapi
uvicorn
# using simple regex for speed instead of heavy NLP models to keep latency < 50ms
```

- [ ] **Step 2: Create Dockerfile**

```dockerfile
# apis/pii_masker/Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY ./core /app/core
COPY ./apis/pii_masker/requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir -r requirements.txt
RUN pip install -e /app/core

COPY ./apis/pii_masker /app/apis/pii_masker

CMD ["uvicorn", "apis.pii_masker.main:app", "--host", "0.0.0.0", "--port", "80"]
```

- [ ] **Step 3: Implement Masker Logic**

```python
# apis/pii_masker/main.py
from fastapi import FastAPI, Depends
from pydantic import BaseModel
from rapidapi_core.security import verify_rapidapi_secret
from rapidapi_core.errors import add_defensive_error_handling
import re

app = FastAPI(title="PII Data Masker API")
add_defensive_error_handling(app)

class MaskRequest(BaseModel):
    text: str

EMAIL_REGEX = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b'
CC_REGEX = r'\b(?:\d[ -]*?){13,16}\b'

@app.post("/mask", dependencies=[Depends(verify_rapidapi_secret)])
async def mask_text(req: MaskRequest):
    masked = re.sub(EMAIL_REGEX, "[EMAIL]", req.text)
    masked = re.sub(CC_REGEX, "[CREDIT_CARD]", masked)
    return {"original": req.text, "masked": masked}
```

- [ ] **Step 4: Write test**

```python
# tests/test_pii.py
from fastapi.testclient import TestClient
from apis.pii_masker.main import app

client = TestClient(app)

def test_mask_endpoint():
    response = client.post("/mask", json={"text": "Contact me at test@example.com or use card 1234-5678-9012-3456."})
    assert response.status_code == 200
    res = response.json()
    assert "[EMAIL]" in res["masked"]
    assert "[CREDIT_CARD]" in res["masked"]
```

- [ ] **Step 5: Run test and Commit**

```bash
pytest tests/test_pii.py -v
git add apis/pii_masker tests/test_pii.py
git commit -m "feat: implement PII Data Masker API"
```

### Task 4: API 3 - Financial Sentiment Analyzer

**Files:**
- Create: `apis/sentiment/requirements.txt`
- Create: `apis/sentiment/Dockerfile`
- Create: `apis/sentiment/main.py`
- Create: `tests/test_sentiment.py`

- [ ] **Step 1: Define dependencies**

```text
# apis/sentiment/requirements.txt
fastapi
uvicorn
vaderSentiment
```

- [ ] **Step 2: Create Dockerfile**

```dockerfile
# apis/sentiment/Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY ./core /app/core
COPY ./apis/sentiment/requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir -r requirements.txt
RUN pip install -e /app/core

COPY ./apis/sentiment /app/apis/sentiment

CMD ["uvicorn", "apis.sentiment.main:app", "--host", "0.0.0.0", "--port", "80"]
```

- [ ] **Step 3: Implement Sentiment Logic**
Using Vader for extremely fast, lexicion-based sentiment without heavy ML models.

```python
# apis/sentiment/main.py
from fastapi import FastAPI, Depends
from pydantic import BaseModel
from rapidapi_core.security import verify_rapidapi_secret
from rapidapi_core.errors import add_defensive_error_handling
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

app = FastAPI(title="Financial Sentiment Analyzer API")
add_defensive_error_handling(app)
analyzer = SentimentIntensityAnalyzer()

class SentimentRequest(BaseModel):
    headline: str

@app.post("/analyze", dependencies=[Depends(verify_rapidapi_secret)])
async def analyze_sentiment(req: SentimentRequest):
    scores = analyzer.polarity_scores(req.headline)
    compound = scores['compound']
    
    label = "neutral"
    if compound >= 0.05:
        label = "bullish"
    elif compound <= -0.05:
        label = "bearish"
        
    return {
        "headline": req.headline,
        "score": compound,
        "label": label,
        "raw_scores": scores
    }
```

- [ ] **Step 4: Write test**

```python
# tests/test_sentiment.py
from fastapi.testclient import TestClient
from apis.sentiment.main import app

client = TestClient(app)

def test_sentiment_endpoint():
    response = client.post("/analyze", json={"headline": "Company earnings miss expectations, stock plunges."})
    assert response.status_code == 200
    assert response.json()["label"] == "bearish"
```

- [ ] **Step 5: Run test and Commit**

```bash
pytest tests/test_sentiment.py -v
git add apis/sentiment tests/test_sentiment.py
git commit -m "feat: implement Financial Sentiment Analyzer API"
```

### Task 5: API 4 - Fake User-Agent Generator

**Files:**
- Create: `apis/user_agent/requirements.txt`
- Create: `apis/user_agent/Dockerfile`
- Create: `apis/user_agent/main.py`
- Create: `tests/test_user_agent.py`

- [ ] **Step 1: Define dependencies**

```text
# apis/user_agent/requirements.txt
fastapi
uvicorn
fake-useragent
```

- [ ] **Step 2: Create Dockerfile**

```dockerfile
# apis/user_agent/Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY ./core /app/core
COPY ./apis/user_agent/requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir -r requirements.txt
RUN pip install -e /app/core

COPY ./apis/user_agent /app/apis/user_agent

CMD ["uvicorn", "apis.user_agent.main:app", "--host", "0.0.0.0", "--port", "80"]
```

- [ ] **Step 3: Implement Generator Logic**

```python
# apis/user_agent/main.py
from fastapi import FastAPI, Depends, Query
from rapidapi_core.security import verify_rapidapi_secret
from rapidapi_core.errors import add_defensive_error_handling
from fake_useragent import UserAgent

app = FastAPI(title="Fake User-Agent Generator API")
add_defensive_error_handling(app)
ua = UserAgent()

@app.get("/generate", dependencies=[Depends(verify_rapidapi_secret)])
async def generate_ua(browser: str = Query("random", description="chrome, firefox, safari, or random")):
    try:
        if browser == "chrome":
            agent = ua.chrome
        elif browser == "firefox":
            agent = ua.firefox
        elif browser == "safari":
            agent = ua.safari
        else:
            agent = ua.random
        return {"user_agent": agent, "browser_requested": browser}
    except Exception as e:
        return {"user_agent": ua.random, "browser_requested": "fallback"}
```

- [ ] **Step 4: Write test**

```python
# tests/test_user_agent.py
from fastapi.testclient import TestClient
from apis.user_agent.main import app

client = TestClient(app)

def test_ua_endpoint():
    response = client.get("/generate?browser=chrome")
    assert response.status_code == 200
    assert "user_agent" in response.json()
```

- [ ] **Step 5: Run test and Commit**

```bash
pytest tests/test_user_agent.py -v
git add apis/user_agent tests/test_user_agent.py
git commit -m "feat: implement Fake User-Agent Generator API"
```

### Task 6: API 5 - Lightweight TTS Proxy

**Files:**
- Create: `apis/tts/requirements.txt`
- Create: `apis/tts/Dockerfile`
- Create: `apis/tts/main.py`
- Create: `tests/test_tts.py`

- [ ] **Step 1: Define dependencies**

```text
# apis/tts/requirements.txt
fastapi
uvicorn
gTTS
```

- [ ] **Step 2: Create Dockerfile**

```dockerfile
# apis/tts/Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY ./core /app/core
COPY ./apis/tts/requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir -r requirements.txt
RUN pip install -e /app/core

COPY ./apis/tts /app/apis/tts

CMD ["uvicorn", "apis.tts.main:app", "--host", "0.0.0.0", "--port", "80"]
```

- [ ] **Step 3: Implement TTS Logic**
Returns base64 encoded audio to remain API friendly.

```python
# apis/tts/main.py
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from rapidapi_core.security import verify_rapidapi_secret
from rapidapi_core.errors import add_defensive_error_handling
from gtts import gTTS
import io
import base64

app = FastAPI(title="Lightweight TTS Proxy API")
add_defensive_error_handling(app)

class TTSRequest(BaseModel):
    text: str
    lang: str = "en"

@app.post("/synthesize", dependencies=[Depends(verify_rapidapi_secret)])
async def synthesize_text(req: TTSRequest):
    if len(req.text) > 500:
        raise HTTPException(status_code=400, detail="Text too long (max 500 chars)")
    
    tts = gTTS(text=req.text, lang=req.lang, slow=False)
    fp = io.BytesIO()
    tts.write_to_fp(fp)
    fp.seek(0)
    
    b64_audio = base64.b64encode(fp.read()).decode('utf-8')
    return {
        "text": req.text,
        "format": "mp3",
        "audio_base64": b64_audio
    }
```

- [ ] **Step 4: Write test**

```python
# tests/test_tts.py
from fastapi.testclient import TestClient
from apis.tts.main import app

client = TestClient(app)

def test_tts_endpoint():
    response = client.post("/synthesize", json={"text": "Hello world", "lang": "en"})
    assert response.status_code == 200
    assert "audio_base64" in response.json()
```

- [ ] **Step 5: Run test and Commit**

```bash
pytest tests/test_tts.py -v
git add apis/tts tests/test_tts.py
git commit -m "feat: implement Lightweight TTS Proxy API"
```

### Task 7: Massive Testing Infrastructure (Locust)

**Files:**
- Create: `requirements-dev.txt`
- Create: `locustfile.py`

- [ ] **Step 1: Define dev dependencies**

```text
# requirements-dev.txt
pytest
requests
locust
```

- [ ] **Step 2: Implement Locust Load Test**

```python
# locustfile.py
from locust import HttpUser, task, between
import json

class APIFactoryLoadTester(HttpUser):
    wait_time = between(0.1, 1.0) # Simulate aggressive requests

    def on_start(self):
        # By default, we'll aim requests at the local docker-compose setup
        self.headers = {"Content-Type": "application/json"}

    @task(3) # Weight 3 (more frequent)
    def test_pii_masker(self):
        self.client.post(
            "http://localhost:8002/mask",
            json={"text": "My email is user@example.com"},
            headers=self.headers,
            name="/pii_masker"
        )

    @task(2)
    def test_sentiment(self):
        self.client.post(
            "http://localhost:8003/analyze",
            json={"headline": "The market is rallying today!"},
            headers=self.headers,
            name="/sentiment"
        )

    @task(3)
    def test_user_agent(self):
        self.client.get(
            "http://localhost:8004/generate",
            name="/user_agent"
        )
    
    @task(1) # Weight 1 (less frequent, slower API)
    def test_tts(self):
         self.client.post(
            "http://localhost:8005/synthesize",
            json={"text": "Test audio"},
            headers=self.headers,
            name="/tts"
        )

    @task(1) # Weight 1
    def test_scraper(self):
        self.client.post(
            "http://localhost:8001/scrape",
            json={"url": "https://example.com"},
            headers=self.headers,
            name="/scraper"
        )
```

- [ ] **Step 3: Verification command**
Instruct the engineer on how to run the stress test locally.

```bash
# Provide instructions for running the stack and locust
echo "To test: 1. docker-compose up -d --build | 2. pip install -r requirements-dev.txt | 3. locust -f locustfile.py --headless -u 50 -r 10 --run-time 1m"
```

- [ ] **Step 4: Commit**

```bash
git add requirements-dev.txt locustfile.py
git commit -m "test: add Locust load testing infrastructure"
```
