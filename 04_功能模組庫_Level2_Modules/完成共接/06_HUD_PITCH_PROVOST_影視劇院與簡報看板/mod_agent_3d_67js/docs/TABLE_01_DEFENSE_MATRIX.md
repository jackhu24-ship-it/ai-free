# TABLE 01 :: V3-SS Resource Allocation & Defense Matrix

| Phase | Component | Hard Gate | Damping / Recovery |
|---|---|---|---|
| Phase 1 Ingress | vram_hysteresis_tmr.py | TMR 2-of-3 vote, finite coords, path locked | Self-heal 1-ch SEU; reject >=2-ch fault |
| Phase 2 Staging | scene_indexer.py | >= 100x scene topology compression | 1.35x Top-K leaf pruning |
| Phase 3 Compute | runner.py + mcp_server.py | VRAM < 50.0 GB, D < 0.92, conf >= 0.95 | Hysteresis 1.35x damp; HITL_8PCT_LOCKED |
| Phase 4 Governance | runner.py + usd_exporter.py | 0.00 MB residual, Zero-PII JSONL, WORM SHA-256 | Pre-ZDR distill + 3-Pass 0xAA->0x55->0x00 |
