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
    slow: bool = False # Control reading speed

@app.post("/synthesize", dependencies=[Depends(verify_rapidapi_secret)])
async def synthesize_text(req: TTSRequest):
    if len(req.text) > 500:
        raise HTTPException(status_code=400, detail="Text too long (max 500 chars)")
    
    try:
        tts = gTTS(text=req.text, lang=req.lang, slow=req.slow)
        fp = io.BytesIO()
        tts.write_to_fp(fp)
        fp.seek(0)
        
        b64_audio = base64.b64encode(fp.read()).decode('utf-8')
        return {
            "text": req.text,
            "format": "mp3",
            "audio_base64": b64_audio
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"TTS synthesis failed: {str(e)}")
