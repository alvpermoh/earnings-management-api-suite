# API Reference: RapidAPI Factory

Welcome to the **RapidAPI Factory** Reference. These APIs are optimized for ultra-low latency, modular scaling, and seamless integration with AI agents.

---

## 1. LLM-Ready Markdown Scraper (Port 8001)
**Purpose:** Fetches web content and converts it into clean Markdown, stripping scripts, styles, and navigation menus.

*   **Endpoint:** `POST /scrape`
*   **Parameters:**
    *   `url` (string, required): The URL to scrape.
    *   `selector` (string, optional): A CSS selector to extract only a specific part of the page (e.g., `article` or `#main-content`).
*   **Success Response (200 OK):**
    ```json
    {
      "url": "https://example.com",
      "markdown": "# Example Domain\nThis domain is for use..."
    }
    ```
*   **Common Errors:**
    *   `400 Bad Request`: Failed to fetch URL or selector not found.
    *   `403 Forbidden`: Missing RapidAPI Proxy Secret.

---

## 2. PII Data Masker (Port 8002)
**Purpose:** Redacts sensitive information (PII) from text with sub-5ms latency.

*   **Endpoint:** `POST /mask`
*   **Parameters:**
    *   `text` (string, required): The text to redact.
    *   `custom_patterns` (array of strings, optional): Custom regex patterns to redact specific internal data (e.g., `["ID-\\d{4}"]`).
*   **Success Response (200 OK):**
    ```json
    {
      "original": "Contact test@example.com",
      "masked": "Contact [EMAIL]"
    }
    ```

---

## 3. Financial Sentiment Analyzer (Port 8003)
**Purpose:** Uses a hybrid lexicon (VADER + Finance context) to categorize financial headlines in milliseconds.

*   **Endpoint:** `POST /analyze`
*   **Parameters:**
    *   `headline` (string, required): The headline to analyze.
*   **Success Response (200 OK):**
    ```json
    {
      "headline": "Nvidia hits all-time high",
      "score": 0.85,
      "label": "bullish",
      "raw_scores": { ... }
    }
    ```

---

## 4. Fake User-Agent Generator (Port 8004)
**Purpose:** Generates realistic browser identifiers for scrapers and privacy tools.

*   **Endpoint:** `GET /generate`
*   **Query Parameters:**
    *   `browser` (string, optional): `chrome`, `firefox`, `safari`, or `random` (default).
    *   `as_header` (boolean, optional): If `true`, returns a dictionary ready for the `headers` field of the `requests` library.
*   **Success Response (200 OK):**
    ```json
    {
      "headers": { "User-Agent": "Mozilla/5.0 ..." },
      "browser_requested": "firefox"
    }
    ```

---

## 5. Lightweight TTS Proxy (Port 8005)
**Purpose:** Fast text-to-speech conversion with Base64 output.

*   **Endpoint:** `POST /synthesize`
*   **Parameters:**
    *   `text` (string, required, max 500 chars): Text to synthesize.
    *   `lang` (string, optional, default: `en`): ISO 639-1 language code.
    *   `slow` (boolean, optional, default: `false`): If `true`, the speech rate is slower.
*   **Success Response (200 OK):**
    ```json
    {
      "audio_base64": "SUQzBAA...",
      "format": "mp3"
    }
    ```

---

## Error Handling Standards
To protect the **RapidAPI Health Score**, all APIs follow these rules:
1.  **Never return 5xx errors.** All internal exceptions are caught and returned as `400 Bad Request` with a descriptive message.
2.  **Stateless Design:** No data is stored between calls.
3.  **Latency Focus:** lexicons and regex are preferred over heavy ML models for real-time performance.
