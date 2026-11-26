# 🌐 PHANTOM GRID :: Autonomous RAG Knowledge Nexus - Live App Guide

## 1. Quickstart & Local Host
```bash
pip install -r requirements.txt
python rag_nexus_web_app.py
```
Open browser at `http://127.0.0.1:8088`.

## 2. API Endpoints
- `GET /healthz`: Health and compute device check (AMD ROCm / CUDA / CPU SIMD).
- `POST /api/v1/query`: Hardware-accelerated dense vector retrieval and answer synthesis.
- `POST /api/v1/ingest`: Dynamic real-time document ingestion and topology indexing.
- `GET /api/v1/topology`: Inspect real-time knowledge chunks and CRC64 status.
