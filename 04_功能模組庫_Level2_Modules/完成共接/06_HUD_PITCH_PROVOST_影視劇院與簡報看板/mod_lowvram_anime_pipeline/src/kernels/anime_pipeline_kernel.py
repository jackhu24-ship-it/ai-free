"""PG-MOD-104 Deterministic Microkernel: VRAM Fuse, 1.35x Damping & 3-Pass ZDR."""

from __future__ import annotations

import hashlib
import re
import time
from dataclasses import dataclass
from enum import Enum
from typing import Dict, Tuple

VRAM_HARD_FUSE_GB = 50.0
DAMPING_FACTOR = 1.35
INGRESS_CEILING_US = 1.85
CJK_PATTERN = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf\uf900-\ufaff]")


class HardwareProfile(str, Enum):
    WIN_6GB_VRAM = "win_6gb_vram"
    WIN_8GB_VRAM = "win_8gb_vram"
    MAC_8GB_UNIFIED = "mac_8gb_unified"
    MAC_16GB_UNIFIED = "mac_16gb_unified"
    CPU_IRIS_XE = "cpu_iris_xe_fallback"


PROFILE_DEFAULTS: Dict[HardwareProfile, Tuple[float, str, int]] = {
    HardwareProfile.WIN_6GB_VRAM: (6.0, "wan2.1-1.3b-fp8", 24),
    HardwareProfile.WIN_8GB_VRAM: (8.0, "framepack-f1-fp8", 30),
    HardwareProfile.MAC_8GB_UNIFIED: (8.0, "framepack-mps-lite", 24),
    HardwareProfile.MAC_16GB_UNIFIED: (16.0, "wan2.1-1.3b-mps", 30),
    HardwareProfile.CPU_IRIS_XE: (0.0, "cpu-keyframe-tween", 24),
}


@dataclass(frozen=True)
class KernelDecision:
    allowed: bool
    reason: str
    damped: bool
    damping_factor: float
    target_backend: str
    target_fps: int
    ingress_us: float


def evaluate_ingress(
    profile: HardwareProfile,
    active_vram_gb: float,
    load_ratio: float,
    text_payload: str = "",
    zero_cjk_mode: bool = False,
) -> KernelDecision:
    """Fast-path deterministic safety & hardware-tier gate."""
    t0 = time.perf_counter_ns()

    if active_vram_gb >= VRAM_HARD_FUSE_GB or load_ratio >= 0.95:
        elapsed_us = (time.perf_counter_ns() - t0) / 1000.0
        return KernelDecision(
            allowed=False,
            reason="E-STOP: VRAM_HARD_FUSE_TRIGGERED",
            damped=True,
            damping_factor=DAMPING_FACTOR,
            target_backend="ZDR_ABORT",
            target_fps=0,
            ingress_us=elapsed_us,
        )

    if zero_cjk_mode and CJK_PATTERN.search(text_payload):
        elapsed_us = (time.perf_counter_ns() - t0) / 1000.0
        return KernelDecision(
            allowed=False,
            reason="BLOCKED: CJK_LEAK_DETECTED_IN_ZERO_CJK_MODE",
            damped=False,
            damping_factor=1.0,
            target_backend="NONE",
            target_fps=0,
            ingress_us=elapsed_us,
        )

    _, base_backend, base_fps = PROFILE_DEFAULTS[profile]
    damped = load_ratio >= 0.70 or profile in (
        HardwareProfile.WIN_6GB_VRAM,
        HardwareProfile.MAC_8GB_UNIFIED,
        HardwareProfile.CPU_IRIS_XE,
    )
    eff_fps = max(12, int(round(base_fps / DAMPING_FACTOR))) if load_ratio >= 0.70 else base_fps
    elapsed_us = (time.perf_counter_ns() - t0) / 1000.0

    return KernelDecision(
        allowed=True,
        reason="PASS",
        damped=damped,
        damping_factor=DAMPING_FACTOR if damped else 1.0,
        target_backend=base_backend,
        target_fps=eff_fps,
        ingress_us=elapsed_us,
    )


def scrub_buffer_zdr(size_bytes: int = 4096) -> Tuple[float, str]:
    """Execute 3-Pass ZDR scrub (0xAA -> 0x55 -> 0x00) and return (residual_mb, worm_id)."""
    buf = bytearray(b"\xFF" * size_bytes)
    for pattern in (0xAA, 0x55, 0x00):
        for i in range(size_bytes):
            buf[i] = pattern
    residual_bytes = sum(1 for b in buf if b != 0)
    residual_mb = round(residual_bytes / (1024.0 * 1024.0), 4)
    digest = hashlib.sha256(f"PG104-ZDR-{size_bytes}-{residual_bytes}".encode("ascii")).hexdigest()[:16].upper()
    return residual_mb, f"WORM-PG104-{digest}"
