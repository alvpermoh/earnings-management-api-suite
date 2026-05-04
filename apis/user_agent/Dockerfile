FROM python:3.11-slim

WORKDIR /app
COPY ./core /app/core
COPY ./apis/user_agent/requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir -r requirements.txt
RUN pip install -e /app/core

COPY ./apis/user_agent /app/apis/user_agent

CMD ["uvicorn", "apis.user_agent.main:app", "--host", "0.0.0.0", "--port", "80"]
