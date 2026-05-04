import requests
import json
import os

def save_results():
    if not os.path.exists('results'):
        os.makedirs('results')

    # 1. SCRAPER
    print("Capturando Scraper...")
    res = requests.post("http://localhost:8001/scrape", json={"url": "https://example.com"}).json()
    with open('results/1_scraper_output.md', 'w', encoding='utf-8') as f:
        f.write(res["markdown"])

    # 2. PII MASKER
    print("Capturando PII Masker...")
    res = requests.post("http://localhost:8002/mask", json={"text": "Email: test@example.com, Phone: 123-456-7890, Card: 4532111122223333"}).json()
    with open('results/2_pii_masker_output.json', 'w', encoding='utf-8') as f:
        json.dump(res, f, indent=2)

    # 3. SENTIMENT
    print("Capturando Sentiment...")
    res = requests.post("http://localhost:8003/analyze", json={"headline": "Market indexes reach new historical highs today!"}).json()
    with open('results/3_sentiment_output.json', 'w', encoding='utf-8') as f:
        json.dump(res, f, indent=2)

    # 4. USER-AGENT
    print("Capturando User-Agent...")
    res = requests.get("http://localhost:8004/generate?browser=chrome").json()
    with open('results/4_user_agent_output.json', 'w', encoding='utf-8') as f:
        json.dump(res, f, indent=2)

    # 5. TTS
    print("Capturando TTS...")
    res = requests.post("http://localhost:8005/synthesize", json={"text": "This is a stored evidence test.", "lang": "en"}).json()
    with open('results/5_tts_output_base64.txt', 'w', encoding='utf-8') as f:
        f.write(res["audio_base64"])
    
    print("\n✅ Todos los resultados han sido guardados en la carpeta 'results/'")

if __name__ == "__main__":
    save_results()
