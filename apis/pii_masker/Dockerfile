FROM python:3.11-slim

WORKDIR /app
COPY ./core /app/core
COPY ./apis/pii_masker/requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir -r requirements.txt
RUN pip install -e /app/core

COPY ./apis/pii_masker /app/apis/pii_masker

CMD ["uvicorn", "apis.pii_masker.main:app", "--host", "0.0.0.0", "--port", "80"]
