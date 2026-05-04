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
    selector: str = None  # Optional CSS selector

@app.post("/scrape", dependencies=[Depends(verify_rapidapi_secret)])
async def scrape_url(req: ScrapeRequest):
    try:
        response = requests.get(req.url, timeout=5)
        response.raise_for_status()
    except requests.RequestException as e:
         raise HTTPException(status_code=400, detail=f"Failed to fetch URL: {str(e)}")

    soup = BeautifulSoup(response.text, 'html.parser')
    
    # Optional CSS selection
    if req.selector:
        selected = soup.select_one(req.selector)
        if not selected:
             raise HTTPException(status_code=400, detail=f"Selector '{req.selector}' not found")
        target = selected
    else:
        target = soup

    # Remove script and style elements from target
    for script in target(["script", "style", "nav", "footer"]):
        script.extract()

    markdown_content = markdownify(str(target), heading_style="ATX").strip()
    return {"url": req.url, "markdown": markdown_content[:5000]}
