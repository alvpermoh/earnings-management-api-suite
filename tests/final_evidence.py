import requests
import json

def show_raw_results():
    # 1. SCRAPER
    print("\n--- [1] RAW RESULT: SCRAPER (HTML -> MARKDOWN) ---")
    res = requests.post("http://localhost:8001/scrape", json={"url": "https://example.com"}).json()
    print(res["markdown"])

    # 2. PII MASKER
    print("\n--- [2] RAW RESULT: PII MASKER (JSON) ---")
    res = requests.post("http://localhost:8002/mask", json={"text": "Email: user@test.com, Card: 4532123456789012"}).json()
    print(json.dumps(res, indent=2))

    # 3. SENTIMENT
    print("\n--- [3] RAW RESULT: SENTIMENT (JSON) ---")
    res = requests.post("http://localhost:8003/analyze", json={"headline": "Apple stock plunges as sales drop"}).json()
    print(json.dumps(res, indent=2))

    # 4. USER-AGENT
    print("\n--- [4] RAW RESULT: USER-AGENT (JSON) ---")
    res = requests.get("http://localhost:8004/generate?browser=firefox").json()
    print(json.dumps(res, indent=2))

    # 5. TTS
    print("\n--- [5] RAW RESULT: TTS (BASE64 PREVIEW) ---")
    res = requests.post("http://localhost:8005/synthesize", json={"text": "Prueba final de voz", "lang": "es"}).json()
    # Mostramos solo los primeros 50 caracteres del Base64 porque es enorme
    print(f"{{ 'audio_base64': '{res['audio_base64'][:50]}...', 'format': 'mp3' }}")

if __name__ == "__main__":
    show_raw_results()
