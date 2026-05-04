from locust import HttpUser, task, between

class APIFactoryLoadTester(HttpUser):
    wait_time = between(0.1, 0.5) # Fast requests

    @task(3)
    def test_pii_masker(self):
        # Using Docker service names as hosts
        self.client.post("http://pii_masker/mask", json={"text": "my email is user@example.com"})

    @task(2)
    def test_sentiment(self):
        self.client.post("http://sentiment/analyze", json={"headline": "The stock market is crashing!"})

    @task(3)
    def test_user_agent(self):
        self.client.get("http://user_agent/generate")
    
    @task(1)
    def test_tts(self):
         self.client.post("http://tts/synthesize", json={"text": "Stress test audio"})

    @task(1)
    def test_scraper(self):
        self.client.post("http://scraper/scrape", json={"url": "https://example.com"})
