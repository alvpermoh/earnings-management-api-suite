from fastapi import FastAPI, Depends
from pydantic import BaseModel
from rapidapi_core.security import verify_rapidapi_secret
from rapidapi_core.errors import add_defensive_error_handling
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

app = FastAPI(title="Financial Sentiment Analyzer API")
add_defensive_error_handling(app)
analyzer = SentimentIntensityAnalyzer()

# HYBRID FINANCIAL LEXICON INJECTION
# Boost accuracy without losing VADER's millisecond speed
FINANCIAL_LEXICON = {
    "bullish": 4.0,
    "bearish": -4.0,
    "rally": 3.0,
    "plunge": -3.5,
    "dividend": 2.0,
    "guidance": 1.5,
    "missed": -2.5,
    "beat": 2.5,
    "shorting": -2.0,
    "long": 1.5,
    "bankrupt": -5.0,
    "all-time high": 3.5,
    "default": -4.0
}
analyzer.lexicon.update(FINANCIAL_LEXICON)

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
