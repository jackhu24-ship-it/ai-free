#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM Grid :: PG-MOD-89-EDGE-NCNN-VISION (mod_edge_ncnn_vision_stream v1.0-SS)
Four-Phase Sovereign Runner:
  _phase1_ingress -> _phase2_staging -> _phase3_compute -> _phase4_governance
Armed with:
  - Fixed-capacity DualStreamRingBuffer (Stream A vision / Stream B UART)
  - 50.0 GB VRAM hard fuse + 75C/82C thermal guard + FPS floor guard
  - Pre-ZDR Zero-PII skill distillation (distilled_skills_ss.jsonl)
  - 3-Pass DoD ZDR (0xAA -> 0x55 -> 0x00, 0.00 MB residue) + WORM SHA-256
  - Optional 8% Sovereign HITL Gate bridge (:9091/api/hitl_enqueue)
"""
from __future__ import annotations

import gc
import hashlib
import json
import math
import sys
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from ..kernels.edge_ncnn_vision_kernel import (
    DetectionBox,
    DualStreamRingBuffer,
    EdgeStreamConfig,
    FrameStepResult,
    NcnnEdgeVisionKernel,
    RingPacket,
    TrackerState,
)


def _try_push_hitl(module_id: str, reason: str, confidence: float) -> Optional[str]:
    """Fail-safe non-blocking bridge to shared src/hitl_gate_bridge.py."""
    try:
        repo_root = Path(__file__).resolve().parents[4]
        src_dir = repo_root / "src"
        if str(src_dir) not in sys.path:
            sys.path.insert(0, str(src_dir))
        from hitl_gate_bridge import enqueue_hitl_gate  # type: ignore

        resp = enqueue_hitl_gate(module_id=module_id, reason=reason, confidence=confidence)
        return str(resp.get("task_id")) if resp.get("pushed") else None
    except Exception:
        return None


class EdgeNcnnVisionRunner:
    """Four-Phase Outer Runner for PG-MOD-89-EDGE-NCNN-VISION."""

    MODULE_ID = "PG-MOD-89-EDGE-NCNN-VISION"

    def __init__(self, config: Optional[EdgeStreamConfig] = None) -> None:
        self.config = config or EdgeStreamConfig()
        self.kernel = NcnnEdgeVisionKernel(self.config)
        self.ring_buffer = DualStreamRingBuffer(capacity=self.config.ring_capacity)

        self._staging_frame: Optional[np.ndarray] = None
        self._staging_tensor: Optional[np.ndarray] = None
        self._last_tick_ns: Optional[int] = None
        self._serial_ready: bool = False
        self._frame_count: int = 0
        self._low_fps_streak: int = 0
        self._damping_hits: int = 0
        self._flicker_blocks: int = 0
        self._sent_commands: List[str] = []
        self._critic_checkpoints = {
            max(1, int(math.floor(self.config.total_steps * r)))
            for r in self.config.critic_ratios
        }

        # Optional background Stream B actuator consumer
        self._stream_b_stop = threading.Event()
        self._stream_b_thread: Optional[threading.Thread] = None
        self._cmd_lock = threading.Lock()

    @property
    def sent_commands(self) -> List[str]:
        with self._cmd_lock:
            return list(self._sent_commands)

    def start_stream_b_consumer(self, poll_interval_s: float = 0.002) -> None:
        """Launch Stream B consumer thread draining DualStreamRingBuffer to UART log."""
        if self._stream_b_thread is not None and self._stream_b_thread.is_alive():
            return
        self._stream_b_stop.clear()

        def _worker() -> None:
            while not self._stream_b_stop.is_set():
                pkt = self.ring_buffer.pop()
                if pkt is not None:
                    with self._cmd_lock:
                        self._sent_commands.append(pkt.uart_cmd)
                else:
                    time.sleep(poll_interval_s)
            # Drain remaining packets before exit
            for pkt in self.ring_buffer.drain():
                with self._cmd_lock:
                    self._sent_commands.append(pkt.uart_cmd)

        self._stream_b_thread = threading.Thread(
            target=_worker, name="PG89-StreamB-UART", daemon=True
        )
        self._stream_b_thread.start()

    def stop_stream_b_consumer(self, timeout: float = 1.0) -> None:
        self._stream_b_stop.set()
        if self._stream_b_thread is not None:
            self._stream_b_thread.join(timeout=timeout)
            self._stream_b_thread = None

    def hot_swap_model(self, new_model_name: str, custom_model: Any = None) -> str:
        """Hot-swap NCNN model variant without resetting damped pan/tilt state."""
        return self.kernel.hot_swap_model(new_model_name, custom_model=custom_model)

    def _phase1_ingress(
        self, frame: np.ndarray, temp_c: float, vram_gb: float
    ) -> Tuple[np.ndarray, bool, Optional[str]]:
        if not isinstance(frame, np.ndarray) or frame.ndim != 3 or frame.shape[2] != 3:
            raise ValueError("Ingress rejected: frame must be a [H, W, 3] NumPy ndarray")
        if frame.size == 0 or not np.isfinite(frame).all():
            raise ValueError("Ingress rejected: frame is empty or contains NaN/Inf")
        if not np.isfinite(temp_c) or not np.isfinite(vram_gb) or vram_gb < 0.0:
            raise ValueError("Ingress rejected: invalid telemetry (temp_c/vram_gb)")

        if not self._serial_ready:
            self._serial_ready = True

        hard_trip: Optional[str] = None
        if vram_gb >= self.config.vram_hard_fuse_gb:
            hard_trip = f"VRAM_HARD_FUSE_TRIPPED({vram_gb:.2f}GB>={self.config.vram_hard_fuse_gb:.1f}GB)"
        elif temp_c >= self.config.temp_trip_c:
            hard_trip = f"THERMAL_HARD_FUSE_TRIPPED({temp_c:.1f}C>={self.config.temp_trip_c:.1f}C)"

        degraded_mode = (temp_c >= self.config.temp_warn_c) or (
            self._low_fps_streak >= self.config.low_fps_streak_limit
        )
        return frame, degraded_mode, hard_trip

    def _phase2_staging(self, frame: np.ndarray, degraded_mode: bool) -> np.ndarray:
        if self._staging_frame is None or self._staging_frame.shape != frame.shape or self._staging_frame.dtype != frame.dtype:
            self._staging_frame = np.zeros_like(frame)
        else:
            self._staging_frame.fill(0)

        np.copyto(self._staging_frame, frame)
        self._staging_tensor = self.kernel.preprocess_frame(
            self._staging_frame, degraded_mode=degraded_mode
        )
        return self._staging_tensor

    def _phase3_compute(
        self,
        tensor: np.ndarray,
        raw_detections: Optional[List[DetectionBox]],
        degraded_mode: bool,
        dt_ms_override: Optional[float] = None,
    ) -> Tuple[List[DetectionBox], float, float, bool, bool, TrackerState, float, str]:
        now_ns = time.monotonic_ns()
        if dt_ms_override is not None:
            fps = min(120.0, 1000.0 / max(float(dt_ms_override), 1e-3))
        elif self._last_tick_ns is None:
            fps = 24.0
        else:
            dt_s = max((now_ns - self._last_tick_ns) / 1e9, 1e-6)
            fps = min(120.0, 1.0 / dt_s)
        self._last_tick_ns = now_ns

        next_step = self._frame_count + 1
        is_critic_step = next_step in self._critic_checkpoints

        detections, pan_deg, tilt_deg, damping_engaged, flicker_blocked, state = (
            self.kernel.infer_and_track(
                tensor,
                raw_detections=raw_detections,
                degraded_mode=degraded_mode,
                force_damping=is_critic_step,
            )
        )
        self._frame_count = next_step
        if damping_engaged:
            self._damping_hits += 1
        if flicker_blocked:
            self._flicker_blocks += 1

        uart_cmd = f"PAN:{pan_deg:.2f},TILT:{tilt_deg:.2f}"
        pkt = RingPacket(
            seq=self._frame_count,
            timestamp_ms=int(time.time() * 1000),
            pan_deg=round(pan_deg, 2),
            tilt_deg=round(tilt_deg, 2),
            state=state.value,
            damping_engaged=damping_engaged,
            class_id=self.kernel.locked_class_id,
            confidence=detections[0].confidence if detections else 0.0,
            uart_cmd=uart_cmd,
        )
        self.ring_buffer.push(pkt)

        # If Stream B consumer thread is not running, consume synchronously
        if self._stream_b_thread is None or not self._stream_b_thread.is_alive():
            popped = self.ring_buffer.pop()
            if popped is not None:
                with self._cmd_lock:
                    self._sent_commands.append(popped.uart_cmd)

        return (
            detections,
            pan_deg,
            tilt_deg,
            damping_engaged,
            flicker_blocked,
            state,
            fps,
            uart_cmd,
            is_critic_step,
        )

    def _phase4_governance(
        self,
        fps: float,
        temp_c: float,
        vram_gb: float,
        detections: List[DetectionBox],
        pan_deg: float,
        tilt_deg: float,
        damping_engaged: bool,
        flicker_blocked: bool,
        state: TrackerState,
        degraded_mode: bool,
        ingress_trip: Optional[str],
        uart_cmd: str,
        critic_checkpoint: bool = False,
    ) -> FrameStepResult:
        if fps < self.config.min_fps_warn:
            self._low_fps_streak += 1
        else:
            self._low_fps_streak = 0

        trip_reason = ingress_trip
        if trip_reason is None and self._frame_count > 1 and fps < self.config.min_fps_trip:
            trip_reason = f"FPS_FLOOR_HARD_TRIP({fps:.2f}<{self.config.min_fps_trip:.1f})"

        circuit_tripped = trip_reason is not None
        zdr_hash: Optional[str] = None
        zdr_residual_mb = 0.0
        hitl_ticket_id: Optional[str] = None

        if circuit_tripped:
            pan_deg = 0.0
            tilt_deg = 0.0
            uart_cmd = "PAN:0.00,TILT:0.00,STOP"
            with self._cmd_lock:
                self._sent_commands.append(uart_cmd)
            state = TrackerState.ZDR_TEARDOWN
            self.kernel.mark_teardown()

            if self.config.push_to_hud:
                hitl_ticket_id = _try_push_hitl(
                    module_id=self.MODULE_ID,
                    reason=f"PG-MOD-89 Circuit Trip: {trip_reason}",
                    confidence=0.10,
                )
            zdr_hash, zdr_residual_mb = self.teardown_and_zdr_purge(
                reason=trip_reason or "CIRCUIT_BREAKER_TRIPPED"
            )
        elif self._low_fps_streak >= self.config.low_fps_streak_limit:
            degraded_mode = True
            state = TrackerState.DEGRADED_SAFE_MODE

        return FrameStepResult(
            timestamp_ms=int(time.time() * 1000),
            fps=round(fps, 2),
            temp_c=round(temp_c, 2),
            vram_gb=round(vram_gb, 2),
            state=state.value,
            detections=detections,
            locked_class_id=self.kernel.locked_class_id,
            class_flicker_blocked=flicker_blocked,
            damped_pan_deg=round(pan_deg, 2),
            damped_tilt_deg=round(tilt_deg, 2),
            damping_engaged=damping_engaged,
            critic_checkpoint=critic_checkpoint,
            model_variant=self.config.model_name,
            degraded_mode=degraded_mode,
            circuit_tripped=circuit_tripped,
            trip_reason=trip_reason,
            uart_cmd=uart_cmd,
            zdr_residual_mb=zdr_residual_mb,
            zdr_receipt_hash=zdr_hash,
            hitl_ticket_id=hitl_ticket_id,
        )

    def step(
        self,
        frame: np.ndarray,
        temp_c: float = 52.0,
        vram_gb: float = 1.4,
        raw_detections: Optional[List[DetectionBox]] = None,
        dt_ms_override: Optional[float] = None,
    ) -> FrameStepResult:
        clean_frame, degraded_mode, ingress_trip = self._phase1_ingress(
            frame, temp_c=temp_c, vram_gb=vram_gb
        )
        if ingress_trip is not None:
            # Fast-path immediate E-STOP without wasting compute on tripped hardware
            return self._phase4_governance(
                fps=0.0,
                temp_c=temp_c,
                vram_gb=vram_gb,
                detections=[],
                pan_deg=0.0,
                tilt_deg=0.0,
                damping_engaged=True,
                flicker_blocked=False,
                state=TrackerState.ZDR_TEARDOWN,
                degraded_mode=True,
                ingress_trip=ingress_trip,
                uart_cmd="PAN:0.00,TILT:0.00,STOP",
            )

        tensor = self._phase2_staging(clean_frame, degraded_mode=degraded_mode)
        (
            detections,
            pan_deg,
            tilt_deg,
            damping_engaged,
            flicker_blocked,
            state,
            fps,
            uart_cmd,
            is_critic_step,
        ) = self._phase3_compute(
            tensor,
            raw_detections=raw_detections,
            degraded_mode=degraded_mode,
            dt_ms_override=dt_ms_override,
        )
        return self._phase4_governance(
            fps=fps,
            temp_c=temp_c,
            vram_gb=vram_gb,
            detections=detections,
            pan_deg=pan_deg,
            tilt_deg=tilt_deg,
            damping_engaged=damping_engaged,
            flicker_blocked=flicker_blocked,
            state=state,
            degraded_mode=degraded_mode,
            ingress_trip=None,
            uart_cmd=uart_cmd,
            critic_checkpoint=is_critic_step,
        )

    def _pre_zdr_distill(self, reason: str, audit_dir: Path) -> None:
        """
        Pre-ZDR Zero-PII Distillation:
        Persists ONLY abstract tuning telemetry (no pixels, no serial paths, no host info).
        """
        rule_entry: Dict[str, Any] = {
            "module_id": self.MODULE_ID,
            "event": reason,
            "frames_processed": self._frame_count,
            "damping_hits": self._damping_hits,
            "class_flicker_blocks": self._flicker_blocks,
            "ring_dropped": self.ring_buffer.dropped_count,
            "pii_stripped": True,
            "distilled_rule": (
                "Enforce 320px/FP16 with 160px thermal fallback, dual-threshold hysteresis "
                "(0.55/0.35), 2-frame class lock, 1.35x jump damping, and 50GB VRAM E-STOP."
            ),
            "timestamp_ms": int(time.time() * 1000),
        }
        distill_path = audit_dir / "distilled_skills_ss.jsonl"
        with distill_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rule_entry, ensure_ascii=True) + "\n")

    @staticmethod
    def _dod_3pass_overwrite(arr: np.ndarray) -> int:
        """Execute 3-Pass DoD overwrite (0xAA -> 0x55 -> 0x00) directly on raw bytes."""
        raw = arr.view(np.uint8)
        raw.fill(0xAA)
        raw.fill(0x55)
        raw.fill(0x00)
        return int(np.count_nonzero(raw))

    def teardown_and_zdr_purge(
        self, reason: str = "NORMAL_SHUTDOWN", write_receipt: bool = True
    ) -> Tuple[str, float]:
        """
        Stop Stream B, execute Pre-ZDR Zero-PII distillation, then 3-Pass DoD ZDR
        (0xAA -> 0x55 -> 0x00) returning (worm_sha256, residual_mb == 0.0).
        """
        self.stop_stream_b_consumer()

        audit_dir = Path(self.config.audit_dir)
        if write_receipt:
            audit_dir.mkdir(parents=True, exist_ok=True)
            self._pre_zdr_distill(reason=reason, audit_dir=audit_dir)

        nonzero_bytes = 0
        if self._staging_frame is not None:
            nonzero_bytes += self._dod_3pass_overwrite(self._staging_frame)
            self._staging_frame = None

        if self._staging_tensor is not None:
            nonzero_bytes += self._dod_3pass_overwrite(self._staging_tensor)
            self._staging_tensor = None

        self.ring_buffer.zeroize()
        self.kernel.zeroize_internal_state()
        self._serial_ready = False
        gc.collect()

        residual_mb = round(nonzero_bytes / (1024.0 * 1024.0), 6)
        payload = {
            "module_id": self.MODULE_ID,
            "canonical_name": "mod_edge_ncnn_vision_stream",
            "reason": reason,
            "frames_processed": self._frame_count,
            "zdr_passes": 3,
            "zdr_pattern": "0xAA->0x55->0x00",
            "residual_mb": residual_mb,
            "zdr_status": "ZERO_RESIDUE_VERIFIED" if residual_mb == 0.0 else "RESIDUE_DETECTED",
            "timestamp_ms": int(time.time() * 1000),
        }
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
        digest = hashlib.sha256(canonical).hexdigest()

        if write_receipt:
            (audit_dir / f"zdr_receipt_{digest[:12]}.json").write_text(
                json.dumps({**payload, "worm_sha256": digest}, indent=2),
                encoding="utf-8",
            )
        return digest, residual_mb
