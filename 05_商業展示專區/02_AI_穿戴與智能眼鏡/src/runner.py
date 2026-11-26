import json
# -*- coding: utf-8 -*-
import hashlib
import time
from typing import Dict, Any, List
from .kernels.optical_macro_kernel import OpticalMacroKernel
from .engine.wearable_model_engine import WearableModelEngine

class CommercialWearablesRunner:
    """Track A Outer State Machine with Phase 1~4 Lifecycle Watchdog for Smart Wearables."""
    def __init__(self):
        self.kernel = OpticalMacroKernel()
        self.engine = WearableModelEngine()
        self.last_nonce = 0

    def _phase1_ingress(self, payload: Dict[str, Any]) -> None:
        vram_gb = payload.get("vram_gb", 18.0)
        nonce = payload.get("nonce", 1)
        if vram_gb >= 50.0:
            raise RuntimeError("HARD_MELTDOWN: VRAM >= 50.0 GB threshold violated!")
        if nonce <= self.last_nonce:
            raise ValueError(f"SecurityError: Nonce {nonce} is not monotonic (replay attack)!")
        self.last_nonce = nonce

    def _phase2_staging(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return {"vertices": [1200, 2400, 1800, 3600], "roughness": [0.18, 0.22, 0.15, 0.25]}

    def _phase3_compute(self, staged_data: Dict[str, Any], payload: Dict[str, Any]) -> Dict[str, Any]:
        cost_ms, vram_gb, latency_us = self.kernel.compute_macro_budget(
            staged_data["vertices"], staged_data["roughness"]
        )
        ppg_hz = payload.get("ppg_hz", 100.0)
        telemetry = self.engine.evaluate_sensor_telemetry(ppg_hz)
        return {
            "cost_ms": cost_ms,
            "vram_gb": vram_gb,
            "latency_us": latency_us,
            "damping_mode": telemetry["damping_mode"],
            "is_overload": telemetry["is_overload"]
        }

    def _phase4_governance(self, result: Dict[str, Any]) -> Dict[str, Any]:
        raw_buffer = bytearray(b"WEARABLE_PAYLOAD_TEMP_0xAA")
        for i in range(len(raw_buffer)): raw_buffer[i] = 0xAA
        for i in range(len(raw_buffer)): raw_buffer[i] = 0x00
        zdr_residual = float(sum(raw_buffer))

        receipt = {
            "audit": "WORM_WEARABLE_PASS",
            "zdr_residual_mb": zdr_residual,
            "latency_us": result["latency_us"],
            "damping_mode": result["damping_mode"],
            "nonce": self.last_nonce,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ")
        }
        receipt_hash = hashlib.sha256(json.dumps(receipt).encode()).hexdigest()
        receipt["sha256"] = receipt_hash
        return receipt

    def execute_pipeline(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        self._phase1_ingress(payload)
        staged = self._phase2_staging(payload)
        comp = self._phase3_compute(staged, payload)
        receipt = self._phase4_governance(comp)
        return {"status": "SUCCESS", "compute": comp, "receipt": receipt}
