from fastapi import FastAPI, Depends
from pydantic import BaseModel
from rapidapi_core.security import verify_rapidapi_secret
from rapidapi_core.errors import add_defensive_error_handling
import re

app = FastAPI(title="PII Data Masker API")
add_defensive_error_handling(app)

class MaskRequest(BaseModel):
    text: str
    custom_patterns: list[str] = [] # Optional list of custom regex strings

EMAIL_REGEX = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b'
CC_REGEX = r'\b(?:\d[ -]*?){13,16}\b'

@app.post("/mask", dependencies=[Depends(verify_rapidapi_secret)])
async def mask_text(req: MaskRequest):
    masked = re.sub(EMAIL_REGEX, "[EMAIL]", req.text)
    masked = re.sub(CC_REGEX, "[CREDIT_CARD]", masked)
    
    # Apply custom patterns
    for pattern in req.custom_patterns:
        try:
            masked = re.sub(pattern, "[REDACTED]", masked)
        except Exception:
            continue # Skip invalid regex
            
    return {"original": req.text, "masked": masked}
