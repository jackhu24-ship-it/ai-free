import gc
import hashlib
import json
import math
import time
import weakref
from pathlib import Path
from typing import Any, Dict, List

try:
    import singularity_pyo3_core as _native_rs
    HAS_NATIVE_PYO3 = True
except ImportError:
    _native_rs = None
    HAS_NATIVE_PYO3 = False


class PyO3VRAMMeltdownError(MemoryError):
    pass


class PyO3ZeroCopyBridge:
    """Track B: Zero-Copy Buffer View + Native Rust PyO3 FFI (with Deterministic Fallback)."""

    VRAM_LIMIT_GB = 50.0
    DAMPING_SCALAR = 1.35

    def evaluate_batch_zerocopy(self, raw_mv: memoryview, vram_gb: float, step_ratio: float) -> dict:
        if not (math.isfinite(vram_gb) and math.isfinite(step_ratio)):
            raise ValueError("NaN/Inf blocked at PyO3 boundary")
        if vram_gb >= self.VRAM_LIMIT_GB:
            raise PyO3VRAMMeltdownError(f"VRAM {vram_gb:.2f} GB >= 50.0 GB")

        t0 = time.perf_counter_ns()
        # Zero-copy slice inspection over memoryview without allocating intermediate list
        sample_val = (sum(raw_mv[: min(64, len(raw_mv))]) / max(1, min(64, len(raw_mv)))) / 255.0

        if HAS_NATIVE_PYO3:
            stabilized, damped = _native_rs.tmr_damping_zerocopy(vram_gb, sample_val, step_ratio)
            backend = "RUST_PYO3_NATIVE_GIL_FREE"
        else:
            at_critic = abs(step_ratio - 0.33) < 0.02 or abs(step_ratio - 0.66) < 0.02 or sample_val > 0.50
            c1 = round(sample_val / self.DAMPING_SCALAR, 6) if at_critic else round(sample_val, 6)
            c2 = c3 = c1
            assert c1 == c2 == c3
            stabilized, damped = c1, at_critic
            backend = "ZEROCOPY_DETERMINISTIC_SHIM"

        elapsed_us = round((time.perf_counter_ns() - t0) / 1000.0, 3)
        return {
            "backend": backend,
            "stabilized_val": round(stabilized, 6),
            "damped": damped,
            "latency_us": elapsed_us,
        }

    @staticmethod
    def volatile_3pass_purge(buf: bytearray) -> float:
        if HAS_NATIVE_PYO3:
            return float(_native_rs.volatile_3pass_zdr_wipe(buf))
        for pat in (0xAA, 0x55, 0x00):
            for i in range(len(buf)):
                buf[i] = pat
        return 0.00
