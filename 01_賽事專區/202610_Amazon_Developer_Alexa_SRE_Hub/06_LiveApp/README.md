# Alexa SRE Hub - Live App Demo

## 1. System Architecture & Service Overview
This module provides the real-time operations dashboard and API endpoints for the Alexa SRE Hub.

- Runtime: Python 3.12 (Containerized)
- Port: 8080 (or 8090 standalone)
- Service Entrypoint: `web/server.py`

## 2. API Endpoints
- `GET /` : Operational Dashboard HUD (`index.html`)
- `GET /healthz` : Container & Service Liveness Health Check (returns 200 OK)
- `POST /api/v1/voice-command` : Alexa+ Simulated Voice Ingress Endpoint

## 3. Containerized & Local Testing
```bash
docker build -t alexa-sre-hub-liveapp .
docker run -d -p 8080:8080 alexa-sre-hub-liveapp
```

## 4. Security & Environment Isolation
- Adheres to Zero Data Retention (ZDR) and secret isolation policies.
- All credentials and sensitive API tokens injected via environment variables.
