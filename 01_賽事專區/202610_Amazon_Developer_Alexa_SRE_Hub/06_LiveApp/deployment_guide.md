# 🌐 Live Demo Access & Deployment Guide

## 1. One-Click Docker Deployment
```bash
docker build -t phantom-grid-alexa-sre .
docker run -d -p 8090:8090 phantom-grid-alexa-sre
```

## 2. Cloud Preview Endpoints
- **Interactive Web UI**: `http://localhost:8090`
- **CLI TUI Live Stream**: `python web/server.py`
