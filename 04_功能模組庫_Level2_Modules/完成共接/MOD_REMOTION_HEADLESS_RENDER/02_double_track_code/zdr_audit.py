# -*- coding: utf-8 -*-
"""
PHANToM Grid :: MOD_REMOTION_HEADLESS_RENDER_V3_SS
zdr_audit.py -- honest zeroisation vault + honest VRAM probe.

Design rules enforced here:
  * A wipe report is only "verified_zero" when a real byte scan of the
    retained buffers finds zero non-final bytes.
  * `passes` is the number of real overwrite passes executed, never a
    decorative constant.
  * A VRAM probe that cannot measure returns used_gb=None and
    measured=False. It never invents a number.
"""
from __future__ import annotations

import hashlib
import math
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence


class ZdrError(RuntimeError):
    pass


def guard_finite(values: Iterable[Any], label: str) -> None:
    """Reject bool / str / NaN / Inf before any numeric gate runs."""
    for value in values:
        if isinstance(value, bool):
            raise ValueError(f"[GUARD-ERR] {label} must be numeric, got bool")
        if not isinstance(value, (int, float)):
            raise ValueError(f"[GUARD-ERR] {label} must be numeric, got {type(value).__name__}")
        if not math.isfinite(float(value)):
            raise ValueError(f"[GUARD-ERR] {label} is NaN/Inf")


@dataclass
class ZdrReport:
    buffers: int
    bytes_wiped: int
    residual_bytes: int
    passes: int
    patterns: List[str]
    sha256: str

    @property
    def residual_mb(self) -> float:
        return round(self.residual_bytes / (1024.0 * 1024.0), 6)

    @property
    def verified_zero(self) -> bool:
        return self.residual_bytes == 0

    def as_dict(self) -> Dict[str, Any]:
        return {
            "buffers": self.buffers,
            "bytes_wiped": self.bytes_wiped,
            "residual_bytes": self.residual_bytes,
            "residual_mb": self.residual_mb,
            "verified_zero": self.verified_zero,
            "passes": self.passes,
            "patterns": list(self.patterns),
            "sha256": self.sha256,
        }


class ZdrVault:
    """Holds bytearray buffers and physically overwrites them on wipe()."""

    PASS_PATTERNS = (0xAA, 0x55, 0x00)

    def __init__(self) -> None:
        self._buffers: List[bytearray] = []

    def allocate(self, size: int) -> bytearray:
        if size <= 0:
            raise ZdrError("allocation size must be > 0")
        buf = bytearray(size)
        self._buffers.append(buf)
        return buf

    def adopt(self, blob: bytes) -> bytearray:
        buf = bytearray(blob)
        self._buffers.append(buf)
        return buf

    @property
    def buffer_count(self) -> int:
        return len(self._buffers)

    @property
    def total_bytes(self) -> int:
        return sum(len(b) for b in self._buffers)

    def scan_residual(self, final_pattern: int = 0x00) -> int:
        residual = 0
        for buf in self._buffers:
            for value in buf:
                if value != final_pattern:
                    residual += 1
        return residual

    def wipe(self, passes: int = 3) -> ZdrReport:
        if passes not in (2, 3):
            raise ZdrError("passes must be 2 (0xAA->0x00) or 3 (0xAA->0x55->0x00)")
        patterns = list(self.PASS_PATTERNS[-passes:])
        bytes_wiped = 0
        for pattern in patterns:
            for buf in self._buffers:
                n = len(buf)
                buf[:] = bytes([pattern]) * n
                bytes_wiped += n
        residual = self.scan_residual(final_pattern=0x00)
        digest_src = f"{self.buffer_count}:{bytes_wiped}:{residual}:{passes}".encode("ascii")
        report = ZdrReport(
            buffers=self.buffer_count,
            bytes_wiped=bytes_wiped,
            residual_bytes=residual,
            passes=passes,
            patterns=[f"0x{p:02X}" for p in patterns],
            sha256=hashlib.sha256(digest_src).hexdigest(),
        )
        return report

    def release(self) -> None:
        self._buffers.clear()


class VramProbe:
    """Honest VRAM probe. Returns measured=False when NVML is unavailable."""

    def __init__(self, limit_gb: float = 50.0) -> None:
        self.limit_gb = float(limit_gb)
        self._nvml = None
        try:  # pragma: no cover - depends on host
            import pynvml  # type: ignore

            pynvml.nvmlInit()
            self._nvml = pynvml
        except Exception:
            self._nvml = None

    def snapshot(self) -> Dict[str, Any]:
        if self._nvml is None:
            return {
                "backend": "UNAVAILABLE",
                "measured": False,
                "used_gb": None,
                "limit_gb": self.limit_gb,
                "tripped": False,
            }
        try:  # pragma: no cover
            handle = self._nvml.nvmlDeviceGetHandleByIndex(0)
            info = self._nvml.nvmlDeviceGetMemoryInfo(handle)
            used_gb = round(info.used / (1024.0 ** 3), 4)
            return {
                "backend": "NVML",
                "measured": True,
                "used_gb": used_gb,
                "limit_gb": self.limit_gb,
                "tripped": used_gb >= self.limit_gb,
            }
        except Exception:
            return {
                "backend": "UNAVAILABLE",
                "measured": False,
                "used_gb": None,
                "limit_gb": self.limit_gb,
                "tripped": False,
            }


def overwrite_and_remove_dir(target: Path) -> int:
    """Overwrite every file in `target` with 0xAA then 0x00, then delete.

    Returns the number of bytes physically overwritten.
    """
    if not target.exists():
        return 0
    written = 0
    for path in sorted(target.rglob("*")):
        if path.is_file():
            size = path.stat().st_size
            with path.open("r+b") as fh:
                fh.seek(0)
                fh.write(bytes([0xAA]) * size)
                fh.flush()
                fh.seek(0)
                fh.write(bytes([0x00]) * size)
                fh.flush()
            written += size * 2
    shutil.rmtree(target, ignore_errors=True)
    return written
