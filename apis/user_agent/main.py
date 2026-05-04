from fastapi import FastAPI, Depends, Query
from rapidapi_core.security import verify_rapidapi_secret
from rapidapi_core.errors import add_defensive_error_handling
from fake_useragent import UserAgent

app = FastAPI(title="Fake User-Agent Generator API")
add_defensive_error_handling(app)
ua = UserAgent()

@app.get("/generate", dependencies=[Depends(verify_rapidapi_secret)])
async def generate_ua(
    browser: str = Query("random", description="chrome, firefox, safari, or random"),
    as_header: bool = Query(False, description="Return as a dictionary ready for requests headers")
):
    try:
        if browser == "chrome":
            agent = ua.chrome
        elif browser == "firefox":
            agent = ua.firefox
        elif browser == "safari":
            agent = ua.safari
        else:
            agent = ua.random
        
        if as_header:
            return {"headers": {"User-Agent": agent}, "browser_requested": browser}
        return {"user_agent": agent, "browser_requested": browser}
    except Exception as e:
        fallback = ua.random
        if as_header:
            return {"headers": {"User-Agent": fallback}, "browser_requested": "fallback"}
        return {"user_agent": fallback, "browser_requested": "fallback"}
