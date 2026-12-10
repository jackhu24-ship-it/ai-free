# 🌐 Live Demo Access & Deployment Guide

## 1. One-Click Docker Deployment
```bash
docker build -t phantom-grid-nebius-nvidia .
docker run -d -p 8080:8080 phantom-grid-nebius-nvidia
```

## 2. Cloud Preview Endpoints
- **Interactive Web UI**: `http://localhost:8080`
- **CLI TUI Live Stream**: `python -m cli.tui_live_stream`
