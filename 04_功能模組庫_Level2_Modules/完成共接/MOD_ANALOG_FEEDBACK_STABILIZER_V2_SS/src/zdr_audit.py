# -*- coding: utf-8 -*-
"""
PHANToM Grid :: MOD_UNIFIED_CAD_OMNI_ENGINE
zdr_audit.py -- Real 2-Pass ZDR scrub + VRAM probe.

Design rule: never report a number that was not measured.
- ZDR residual is computed by scanning every registered buffer after the wipe.
- VRAM is read from NVML (pynvml) or nvidia-smi. If neither exists the probe
  returns UNMEASURED instead of inventing a figure.
"""
from __future__ import annotations

import gc
import hashlib
import json
import math
import shutil
import subprocess
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence


class ZdrError(RuntimeError):
    pass


@dataclass
class ZdrReport:
    buffers: int
    bytes_wiped: int
    residual_bytes: int
    residual_mb: float
    verified_zero: bool
    passes: int
    sha256: str

    def as_dict(self) -> Dict[str, Any]:
        return {
            "buffers": self.buffers,
            "bytes_wiped": self.bytes_wiped,
            "residual_bytes": self.residual_bytes,
            "residual_mb": self.residual_mb,
            "verified_zero": self.verified_zero,
            "passes": self.passes,
            "sha256": self.sha256,
        }


class ZdrVault:
    """Tracks every sensitive buffer and physically overwrites it twice."""

    PASS_ONE = 0xAA
    PASS_TWO = 0x00

    def __init__(self) -> None:
        self._buffers: List[bytearray] = []
        self.last_report: Optional[ZdrReport] = None

    def register(self, buf: bytearray) -> bytearray:
        if not isinstance(buf, bytearray):
            raise TypeError("ZdrVault only accepts bytearray buffers")
        self._buffers.append(buf)
        return buf

    def allocate(self, size: int) -> bytearray:
        return self.register(bytearray(size))

    @property
    def buffer_count(self) -> int:
        return len(self._buffers)

    def scan_residual(self) -> int:
        """Count bytes that are not the final zero pattern (tamper-evident audit)."""
        residual = 0
        for buf in self._buffers:
            for value in buf:
                if value != self.PASS_TWO:
                    residual += 1
        return residual

    def wipe(self, payload: Optional[Dict[str, Any]] = None, passes: int = 2) -> ZdrReport:
        """Overwrite every registered buffer with ``passes`` patterns.

        The reported ``passes`` value is the real number of overwrite sweeps
        performed, never a hard-coded claim.
        """
        if passes not in (2, 3):
            raise ZdrError("passes must be 2 or 3")
        patterns = [self.PASS_ONE, 0x55, self.PASS_TWO][-passes:]
        total = 0
        for pattern in patterns:
            for buf in self._buffers:
                for i in range(len(buf)):
                    buf[i] = pattern
        for buf in self._buffers:
            total += len(buf)

        final = patterns[-1]
        residual = 0
        for buf in self._buffers:
            for value in buf:
                if value != final:
                    residual += 1

        verified = residual == 0
        digest_src = json.dumps(payload or {}, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        report = ZdrReport(
            buffers=len(self._buffers),
            bytes_wiped=total,
            residual_bytes=residual,
            residual_mb=round(residual / (1024 * 1024), 6),
            verified_zero=verified,
            passes=len(patterns),
            sha256=hashlib.sha256(digest_src.encode("utf-8")).hexdigest(),
        )
        self.last_report = report
        gc.collect()
        return report


class VramProbe:
    """Best-effort GPU memory probe with explicit UNMEASURED semantics."""

    def __init__(self, limit_gb: float = 50.0) -> None:
        self.limit_gb = float(limit_gb)
        self.backend = "UNAVAILABLE"
        self._nvml = None
        self._handle = None
        self._smi = shutil.which("nvidia-smi")

        try:
            import pynvml  # type: ignore

            pynvml.nvmlInit()
            self._nvml = pynvml
            self._handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            self.backend = "NVML"
        except Exception:
            if self._smi:
                self.backend = "NVIDIA-SMI"

    def used_gb(self) -> Optional[float]:
        if self._nvml is not None and self._handle is not None:
            try:
                info = self._nvml.nvmlDeviceGetMemoryInfo(self._handle)
                return round(info.used / (1024 ** 3), 4)
            except Exception:
                return None
        if self._smi:
            try:
                out = subprocess.run(
                    [self._smi, "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                    capture_output=True,
                    text=True,
                    timeout=10,
                )
                first = out.stdout.strip().splitlines()[0]
                return round(float(first) / 1024.0, 4)
            except Exception:
                return None
        return None

    def snapshot(self) -> Dict[str, Any]:
        used = self.used_gb()
        return {
            "backend": self.backend,
            "measured": used is not None,
            "used_gb": used,
            "limit_gb": self.limit_gb,
            "tripped": (used is not None and used >= self.limit_gb),
        }

    def assert_below_limit(self) -> Dict[str, Any]:
        snap = self.snapshot()
        if snap["tripped"]:
            raise MemoryError(
                f"[VRAM-ESTOP] measured {snap['used_gb']}GB >= limit {self.limit_gb}GB"
            )
        return snap


def guard_finite(values: Sequence[float], label: str = "value") -> None:
    for v in values:
        if not isinstance(v, (int, float)) or isinstance(v, bool):
            raise ValueError(f"[INGRESS-ERR] {label} must be numeric, got {type(v).__name__}")
        if math.isnan(v) or math.isinf(v):
            raise ValueError(f"[INGRESS-ERR] {label} is NaN/Inf")
