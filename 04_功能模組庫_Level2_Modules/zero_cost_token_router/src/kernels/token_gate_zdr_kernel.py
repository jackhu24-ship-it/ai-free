# -*- coding: utf-8 -*-
"""
PHANToM Grid - Track B2 Kernel: Microsecond Token Gate, Paid Cloud Physical Lock & 2-Pass ZDR Wiper
Pure ASCII Compliant.
"""
from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass
from typing import Tuple

VRAM_HARD_LIMIT_GB = 50.0
VRAM_WARN_LIMIT_GB = 48.0
TOKEN_TIER1_CEILING = 4096
RIGID_DAMPING_FACTOR = 1.35


class VRAMCircuitBreakerError(RuntimeError):
    pass


class TokenIngressValidationError(ValueError):
    pass


@dataclass
class TokenGateAudit:
    dispatch_latency_us: float
    vram_breaker_tripped: bool
    damping_scalar: float
    zdr_verified: bool
    zdr_residual_mb: float
    worm_receipt_id: str


class TokenGateZDRKernel:
    def __init__(self, damping_factor: float = RIGID_DAMPING_FACTOR) -> None:
        if abs(damping_factor - RIGID_DAMPING_FACTOR) > 1e-9:
            raise ValueError(f"Damping factor must remain locked at {RIGID_DAMPING_FACTOR}")
        self.damping_factor = damping_factor

    def validate_ingress_and_vram(
        self,
        prompt_tokens: int,
        complexity_score: float,
        vram_gb: float,
    ) -> Tuple[float, float]:
        t0 = time.perf_counter_ns()
        if prompt_tokens < 0 or not (0.0 <= complexity_score <= 1.0):
            raise TokenIngressValidationError("Invalid token count or complexity score out of [0.0, 1.0]")
        if vram_gb >= VRAM_HARD_LIMIT_GB:
            raise VRAMCircuitBreakerError(
                f"CRITICAL TRIP: VRAM {vram_gb:.2f} GB >= {VRAM_HARD_LIMIT_GB:.2f} GB hard limit"
            )
        damping = self.damping_factor if (vram_gb >= VRAM_WARN_LIMIT_GB or prompt_tokens > TOKEN_TIER1_CEILING) else 1.0
        elapsed_us = (time.perf_counter_ns() - t0) / 1000.0
        return elapsed_us, damping

    @staticmethod
    def wipe_2pass_and_sign(transient_buf: bytearray, task_id: str) -> Tuple[bool, float, str]:
        size = len(transient_buf)
        for i in range(size):
            transient_buf[i] = 0xAA
        pass1_ok = all(b == 0xAA for b in transient_buf)

        for i in range(size):
            transient_buf[i] = 0x00
        residual_bytes = sum(1 for b in transient_buf if b != 0x00)
        residual_mb = round(residual_bytes / (1024.0 * 1024.0), 6)

        if not pass1_ok or residual_bytes != 0:
            raise RuntimeError("ZDR 2-Pass memory wipe verification failed!")

        digest = hashlib.sha256(f"PG-MOD-44:{task_id}:{size}:0xAA->0x00".encode("ascii")).hexdigest()[:16].upper()
        return True, residual_mb, f"WORM-TOK-{digest}"
