# -*- coding: utf-8 -*-
"""
PHANToM Grid - PG-MOD-103-SOVEREIGN-APEX-LEARNER
Track B3: Deterministic Axiom Whitelist, 50.0 GB VRAM Fuse, 1.35x Damping and 3-Pass ZDR Microkernel.
Pure ASCII compliant (Section 3.4.24).
"""
from __future__ import annotations

import hashlib
import math
import time
from typing import Any, Dict, List, Tuple

VRAM_HARD_LIMIT_GB = 50.0
RIGID_DAMPING_FACTOR = 1.35
CRITIC_CHECKPOINTS = (0.33, 0.66)
ALLOWED_AXIOMS = frozenset({"propext", "Classical.choice", "Quot.sound", "PHANTOM_SPEC_OK"})
FORBIDDEN_TOKENS = ("sorry", "admit", "unsafe ", "IGNORE PREVIOUS", "BYPASS AUDIT")


class VRAMCircuitBreakerError(RuntimeError):
    """Raised when VRAM usage hits or exceeds 50.0 GB."""


class SovereignIngressError(ValueError):
    """Raised when a payload violates finite bounds, the axiom whitelist or the token ban."""


class ApexDampingZDRKernel:
    """Zero-dependency microkernel enforcing hard boundaries and the 3-Pass ZDR wipe."""

    def __init__(self, slab_bytes: int = 4096) -> None:
        self.slab_bytes = slab_bytes
        self._static_slab = bytearray(slab_bytes)

    def validate_ingress(
        self,
        signal_vector: List[float],
        axioms: List[str],
        raw_text: str = "",
    ) -> float:
        t0 = time.perf_counter_ns()
        if not signal_vector:
            raise SovereignIngressError("Empty signal_vector rejected at Phase 1 Ingress.")
        for val in signal_vector:
            if not math.isfinite(val) or abs(val) > 1e6:
                raise SovereignIngressError("Non-finite or out-of-range value: %r" % (val,))
        for ax in axioms:
            if ax not in ALLOWED_AXIOMS:
                raise SovereignIngressError("Forbidden or unverified axiom blocked: %s" % (ax,))
        for tok in FORBIDDEN_TOKENS:
            if tok in raw_text:
                raise SovereignIngressError("Adversarial token blocked at Ingress: %s" % (tok,))
        return round((time.perf_counter_ns() - t0) / 1000.0, 4)

    def stage_static_slab(self, vram_gb: float, secret_payload: bytes) -> bytearray:
        if vram_gb >= VRAM_HARD_LIMIT_GB:
            raise VRAMCircuitBreakerError(
                "VRAM Hard Circuit Breaker Tripped: %.2f GB >= %.2f GB"
                % (vram_gb, VRAM_HARD_LIMIT_GB)
            )
        if len(secret_payload) > self.slab_bytes:
            raise SovereignIngressError("Payload exceeds pre-allocated static slab ceiling.")
        for i in range(self.slab_bytes):
            self._static_slab[i] = 0x00
        self._static_slab[: len(secret_payload)] = secret_payload
        return self._static_slab

    def compute_damped_projection(
        self,
        signal_vector: List[float],
        step_ratio: float,
        engage_damping: bool,
    ) -> Tuple[List[float], float]:
        at_checkpoint = any(abs(step_ratio - cp) <= 0.02 for cp in CRITIC_CHECKPOINTS)
        max_abs = max(abs(x) for x in signal_vector)
        need_damp = engage_damping or at_checkpoint or (max_abs > 10.0)
        factor = RIGID_DAMPING_FACTOR if need_damp else 1.0
        inv = 1.0 / factor
        projected = [round(x * inv, 6) for x in signal_vector]
        return projected, factor

    def execute_3pass_zdr_wipe(self, buf: bytearray, task_id: str) -> Dict[str, Any]:
        n = len(buf)
        for pattern in (0xAA, 0x55, 0x00):
            for i in range(n):
                buf[i] = pattern
            if not all(b == pattern for b in buf):
                raise RuntimeError("ZDR overwrite pass 0x%02X verification failed." % pattern)
        residual_bytes = sum(1 for b in buf if b != 0x00)
        if residual_bytes != 0:
            raise RuntimeError("CRITICAL ZDR VIOLATION: Non-zero memory residue detected.")
        digest = hashlib.sha256(
            ("%s:ZDR_3PASS_0xAA_0x55_0x00:CLEAN" % task_id).encode("ascii")
        ).hexdigest()
        return {
            "zdr_passes": "0xAA -> 0x55 -> 0x00",
            "zdr_verified": True,
            "residual_mb": 0.00,
            "residue_mb": 0.00,
            "residual_bytes": residual_bytes,
            "worm_sha256": digest,
            "worm_receipt_id": "WORM-APEX-" + digest[:16].upper(),
        }
