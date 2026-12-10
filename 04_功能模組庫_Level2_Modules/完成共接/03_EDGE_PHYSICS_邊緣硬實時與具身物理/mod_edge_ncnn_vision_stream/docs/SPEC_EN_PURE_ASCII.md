# PG-MOD-89-EDGE-NCNN-VISION :: Pure ASCII Technical Specification

- Module ID: `PG-MOD-89-EDGE-NCNN-VISION`
- Canonical Name: `mod_edge_ncnn_vision_stream`
- Version: `v1.0-SS`
- Target Domain: Edge ARM/Pi5 NCNN FP16 Vision Inference + Dual-Stream Lock-Free Ring Buffer + 1.35x Damped Pan-Tilt Gimbal Control

## 1. Tensor & Control Packet Signatures
- Ingress Frame: `np.ndarray[H, W, 3]`, `uint8` or finite `float32`, optional vertical flip.
- Staged Tensor: `np.ndarray[320, 320, 3]`, `float16` (or `160x160` in `DEGRADED_SAFE_MODE`), contiguous memory.
- Detection Box: `[x1, y1, x2, y2, confidence, class_id]` normalized to `[0.0, 1.0]`.
- Ring Buffer Packet: `{seq, timestamp_ms, pan_deg, tilt_deg, state, damping_engaged, class_id, confidence}`.
- UART Output Packet: `PAN:<f32>,TILT:<f32>` (emergency: `PAN:0.00,TILT:0.00,STOP`).

## 2. Mathematical Manifold & Anti-Jitter Control Law
- Normalized Centroid: `cx = (x1 + x2) - 1.0`, `cy = (y1 + y2) - 1.0` clamped to `[-1.0, 1.0]`.
- Confidence Hysteresis:
  - Acquire new target only if `conf >= conf_acquire` (default `0.55`).
  - Maintain locked target while `conf >= conf_hold` (default `0.35`).
- Class-Switch Anti-Flicker (Mouse-to-Spoon Guard):
  - Reject single-frame class ID flips unless new class persists for `>= class_switch_confirm_frames` (default `2`) or has `conf >= conf_acquire + 0.20`.
- Damped Centroid Update:
  - `s_t = (1 - alpha_eff) * s_{t-1} + alpha_eff * z_t`
  - If `||z_t - z_{t-1}||_2 > jump_threshold` (`0.25`), `alpha_eff = ema_alpha / 1.35` (`damping_engaged = True`).
  - Pan/Tilt Mapping: `pan_deg = clip(s_x * 45.0, -45.0, 45.0)`, `tilt_deg = clip(-s_y * 35.0, -35.0, 35.0)`.

## 3. Hard Safety Invariants
- VRAM Hard Fuse: `vram_used_gb >= 50.0` -> immediate `ZDR_TEARDOWN` + motor E-STOP.
- Thermal Guard: `temp_c >= 75.0` -> `DEGRADED_SAFE_MODE` (`160x160`); `temp_c >= 82.0` -> `ZDR_TEARDOWN` + motor E-STOP.
- FPS Floor Guard: `fps < 15.0` for `>= 3` consecutive frames -> `DEGRADED_SAFE_MODE`; `< 8.0` -> `ZDR_TEARDOWN`.
- Pre-ZDR Zero-PII Distillation: append abstract telemetry/tuning rules (zero pixels, zero device serials) to `assets/audit_receipts/distilled_skills_ss.jsonl`.
- 3-Pass DoD ZDR: overwrite staging frame/tensor buffers with `0xAA -> 0x55 -> 0x00`, release references, verify `0.00 MB` residual, emit WORM SHA-256 receipt.
- 8% Sovereign HITL Gate: on circuit trip or severe low-confidence anomaly, optionally dispatch ticket to `http://127.0.0.1:9091/api/hitl_enqueue` (`push_to_hud=False` in offline tests).
