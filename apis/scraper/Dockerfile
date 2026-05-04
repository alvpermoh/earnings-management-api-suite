FROM python:3.11-slim

WORKDIR /app
COPY ./core /app/core
COPY ./apis/scraper/requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir -r requirements.txt
RUN pip install -e /app/core

COPY ./apis/scraper /app/apis/scraper

CMD ["uvicorn", "apis.scraper.main:app", "--host", "0.0.0.0", "--port", "80"]
