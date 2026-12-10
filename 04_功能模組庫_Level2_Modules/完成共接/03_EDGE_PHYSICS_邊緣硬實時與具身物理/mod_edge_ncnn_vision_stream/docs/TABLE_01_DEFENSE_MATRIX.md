# PG-MOD-89-EDGE-NCNN-VISION :: Table 01 Defense and Resource Matrix

| Lifecycle Phase | Core Responsibility | Compute & Routing | Defense & Fuse Mechanism | ZDR & Audit Requirement |
| :--- | :--- | :--- | :--- | :--- |
| Phase 1: Ingress | Validate `[H,W,3]` finite frame, `temp_c`, `vram_gb`, model whitelist | Zero-cost local Python/NumPy or Rust edge host (`$0`) | Reject NaN/Inf/empty tensors; hard trip if `vram_gb >= 50.0` | Log sanitized metadata only; zero raw pixel persistence |
| Phase 2: Staging | Reuse fixed staging frame & 320x320 FP16 tensor (160x160 if degraded) | Zero-realloc static buffer pool + lock-free ring slots | Pre-bounded ring capacity prevents OOM under burst load | Explicit buffer zeroing before reuse; strict ownership |
| Phase 3: Compute | NCNN/sandbox detect, confidence hysteresis, class-lock, 1.35x damped Pan-Tilt | Dual-stream Stream A (vision) decoupled from Stream B (UART) | Dual threshold (acquire 0.55 / hold 0.35), class persistence >= 2 frames | Track normalized centroids only; drop raw frames immediately |
| Phase 4: Governance | Monitor VRAM < 50GB, SoC < 82C, FPS >= 15, dispatch 8% HITL on trips | Deterministic watchdog (< 1.85us kernel overhead target) | Immediate motor `PAN:0.00,TILT:0.00,STOP` + HITL ticket to `:9091` | Pre-ZDR Zero-PII distill + 3-Pass DoD (`0xAA->0x55->0x00`, `0.00 MB`) + WORM |
