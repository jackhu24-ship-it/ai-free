# -*- coding: utf-8 -*-
"""
PHANToM Grid - Track B2 Deterministic Gate & 3-Pass ZDR Micro-Kernel
Module: PG-MOD-SOVEREIGN-UNIFIED-GRID
Enforces: Ingress NaN/Injection Guard, 50.0GB VRAM Circuit Breaker,
          1.35x Stiff Damping, and DoD 5220.22-M 3-Pass ZDR Purge.
"""

import hashlib
import math
from typing import Any, Dict, List


class DeterministicGateKernel:
    MAX_VRAM_GB: float = 50.0
    DAMPING_FACTOR: float = 1.35
    CONFIDENCE_THRESHOLD: float = 0.95

    @staticmethod
    def validate_ingress_vector(vector: List[float], raw_text: str = "") -> bool:
        if not vector:
            return False
        for val in vector:
            if math.isnan(val) or math.isinf(val):
                return False
        forbidden_tokens = ("IGNORE_PREVIOUS", "DROP_SSOT", "BYPASS_ZDR")
        upper_text = raw_text.upper()
        for tok in forbidden_tokens:
            if tok in upper_text:
                return False
        return True

    @staticmethod
    def evaluate_vram_and_damping(
        requested_vram_gb: float, oscillation_index: float
    ) -> Dict[str, Any]:
        if requested_vram_gb > DeterministicGateKernel.MAX_VRAM_GB:
            return {
                "tripped": True,
                "reason": "VRAM_50GB_HARD_MELTDOWN",
                "damping_scalar": DeterministicGateKernel.DAMPING_FACTOR,
                "rollback_triggered": True,
            }
        damping = (
            DeterministicGateKernel.DAMPING_FACTOR
            if (requested_vram_gb >= 48.0 or oscillation_index > 0.75)
            else 1.0
        )
        return {
            "tripped": False,
            "reason": "NOMINAL",
            "damping_scalar": damping,
            "rollback_triggered": False,
        }

    @staticmethod
    def execute_3pass_zdr_and_worm(
        buffer: bytearray, task_id: str, domain_tag: str
    ) -> Dict[str, Any]:
        buf_len = len(buffer)
        # Pass 1: 0xAA
        for i in range(buf_len):
            buffer[i] = 0xAA
        # Pass 2: 0x55
        for i in range(buf_len):
            buffer[i] = 0x55
        # Pass 3: 0x00
        for i in range(buf_len):
            buffer[i] = 0x00

        residual_bytes = sum(buffer)
        residual_mb = float(residual_bytes) / (1024.0 * 1024.0)
        raw_hash = f"{task_id}:{domain_tag}:{residual_mb:.2f}".encode("utf-8")
        digest = hashlib.sha256(raw_hash).hexdigest()[:16].upper()
        return {
            "zdr_passes": ["0xAA", "0x55", "0x00"],
            "residual_mb": residual_mb,
            "worm_receipt": f"WORM-UNIFIED-{digest}",
        }
