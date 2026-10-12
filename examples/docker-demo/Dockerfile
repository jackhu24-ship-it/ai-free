FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt || true

COPY . .

ENV PYTHONUNBUFFERED=1
ENV ENVIRONMENT=production-mainnet

CMD ["python", "demo_app.py"]
