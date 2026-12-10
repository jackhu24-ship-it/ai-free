#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM Grid :: PG-MOD-89-EDGE-NCNN-VISION Dual-Stream Pipeline Hook
- Stream A (STREAM_A_CONTROL): Pan/Tilt gimbal commands & damping state
- Stream B (STREAM_B_TELEMETRY): Thermal, FPS, 50GB VRAM fuse & WORM audit events
"""
from __future__ import annotations

import time
from typing import Any, Callable, Dict, List, Optional

import numpy as np

from .zdr_audit import EdgeZdrAuditor


class DualStreamEdgePipelineHook:
    """
    Event-bus adapter binding EdgeNcnnVisionRunner to external control & telemetry sinks.
    """

    def __init__(
        self,
        runner: Any,
        control_sink: Optional[Callable[[Dict[str, Any]], None]] = None,
        telemetry_sink: Optional[Callable[[Dict[str, Any]], None]] = None,
        auditor: Optional[EdgeZdrAuditor] = None,
    ) -> None:
        self.runner = runner
        self.control_sink = control_sink or (lambda _: None)
        self.telemetry_sink = telemetry_sink or (lambda _: None)
        self.auditor = auditor or EdgeZdrAuditor(module_id="PG-MOD-89-EDGE-NCNN-VISION")
        self._event_log: List[Dict[str, Any]] = []

    def on_vision_frame(
        self,
        frame: np.ndarray,
        temp_c: float = 52.0,
        vram_gb: float = 1.4,
        raw_detections: Optional[List[Any]] = None,
        dt_ms_override: Optional[float] = None,
    ) -> Dict[str, Any]:
        t0_ns = time.monotonic_ns()
        step_res = self.runner.step(
            frame,
            temp_c=temp_c,
            vram_gb=vram_gb,
            raw_detections=raw_detections,
            dt_ms_override=dt_ms_override,
        )
        elapsed_ms = (time.monotonic_ns() - t0_ns) / 1e6

        control_packet = {
            "stream": "STREAM_A_CONTROL",
            "timestamp_ms": step_res.timestamp_ms,
            "pan_deg": step_res.damped_pan_deg,
            "tilt_deg": step_res.damped_tilt_deg,
            "uart_cmd": step_res.uart_cmd,
            "damping_engaged": step_res.damping_engaged,
            "state": step_res.state,
            "circuit_tripped": step_res.circuit_tripped,
        }
        self.control_sink(control_packet)

        telemetry_packet = {
            "stream": "STREAM_B_TELEMETRY",
            "event": (
                "EDGE_NCNN_CIRCUIT_TRIPPED"
                if step_res.circuit_tripped
                else "EDGE_NCNN_STEP_COMMITTED"
            ),
            "fps": step_res.fps,
            "temp_c": step_res.temp_c,
            "vram_gb": step_res.vram_gb,
            "latency_ms": round(elapsed_ms, 4),
            "state": step_res.state,
            "locked_class_id": step_res.locked_class_id,
            "class_flicker_blocked": step_res.class_flicker_blocked,
            "degraded_mode": step_res.degraded_mode,
            "trip_reason": step_res.trip_reason,
            "detections_count": len(step_res.detections),
            "zdr_residual_mb": step_res.zdr_residual_mb,
            "zdr_receipt_hash": step_res.zdr_receipt_hash,
        }
        self.telemetry_sink(telemetry_packet)
        self._event_log.append(telemetry_packet)

        return {
            "step_result": step_res,
            "control_packet": control_packet,
            "telemetry_packet": telemetry_packet,
        }

    def shutdown_and_audit(
        self, buffers: List[np.ndarray], audit_dir: str, purge_runner: bool = True
    ) -> Dict[str, Any]:
        runner_zdr_hash: Optional[str] = None
        runner_residual_mb = 0.0
        if purge_runner and hasattr(self.runner, "teardown_and_zdr_purge"):
            runner_zdr_hash, runner_residual_mb = self.runner.teardown_and_zdr_purge(
                reason="PIPELINE_HOOK_SHUTDOWN", write_receipt=False
            )

        purge_info = self.auditor.purge_numpy_buffers(buffers)
        total_residual = round(purge_info["residual_mb"] + runner_residual_mb, 6)
        last = self._event_log[-1] if self._event_log else {}
        receipt = self.auditor.emit_worm_receipt(
            latency_ms=float(last.get("latency_ms", 0.0)),
            fps=float(last.get("fps", 0.0)),
            temp_c=float(last.get("temp_c", 0.0)),
            vram_gb=float(last.get("vram_gb", 0.0)),
            wiped_bytes=purge_info["wiped_bytes"],
            residual_mb=total_residual,
            audit_dir=audit_dir,
        )
        return {
            "purge": purge_info,
            "runner_zdr_hash": runner_zdr_hash,
            "total_residual_mb": total_residual,
            "worm_receipt": receipt,
            "events_emitted": len(self._event_log),
        }
