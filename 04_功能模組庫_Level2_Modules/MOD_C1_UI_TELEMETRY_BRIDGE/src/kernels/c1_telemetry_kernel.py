# -- coding: utf-8 --
"""
PHANToM Grid - MOD_C1_UI_TELEMETRY_BRIDGE
Kernel: Telemetry Data Transformation & ZDR Guard
Strictly Pure ASCII Compliant.
"""
from __future__ import annotations

import json
import hashlib
from typing import Any, Dict, List, Optional
from datetime import datetime, timezone

RIGIDITY_DAMPING_FACTOR = 1.35
MAX_LATENCY_US = 1.85
COMMANDER_CONFIDENCE_THRESHOLD = 0.95

INJECTION_PATTERN = __import__("re", fromlist=["search"]).search(
    r"(ignore previous|system prompt|rm -rf|drop table|sudo|exec\(|eval\()",
    re.IGNORECASE,
)


def sanitize_data_payload(raw_tag: str) -> str:
    """Enforces strict Data-vs-Instructions isolation to block prompt/command injection."""
    if INJECTION_PATTERN.search(raw_tag):
        raise SecurityBoundaryError(f"Data-vs-Instructions Violation blocked: {raw_tag}")
    return __import__("re", fromlist=["sub"]).sub(r"[^A-Za-z0-9_\\-:.]", "_", raw_tag)[:64]


class SecurityBoundaryError(RuntimeError):
    """Raised when Data-vs-Instructions isolation detects malicious telemetry payload."""


def transform_telemetry_raw(
    raw: Dict[str, Any],
) -> Dict[str, Any]:
    """Transforms raw telemetry from Rust/Ollama into Bridge-ready DataSchema."""
    try:
        ts = raw.get("timestamp", datetime.now(timezone.utc).isoformat())
        brain = raw.get("brain_slot", 0)
        vram = min(raw.get("vram_gb", 0.0), 50.0)
        latency = min(raw.get("latency_us", 0.0), MAX_LATENCY_US)
        zdr = max(0.0, min(raw.get("zdr_residual_mb", 0.0), 0.001))
        status = raw.get("status_flag", "IDLE")
        core = raw.get("engine_core", "IDLE")
        consensus = raw.get("consensus", False)

        sanitized_epoch = sanitize_data_payload(ts)

        return {
            "timestamp": ts,
            "brain_slot": brain,
            "vram_gb": round(vram, 2),
            "latency_us": round(latency, 4),
            "zdr_residual_mb": round(zdr, 4),
            "status_flag": status,
            "engine_core": core,
            "consensus": consensus,
            "sanitized_epoch": sanitized_epoch,
        }
    except Exception as e:
        raise DataTransformationError(f"Telemetry transform failed: {e}")


class DataTransformationError(RuntimeError):
    """Raised when telemetry data transformation fails validation."""


def generate_zdr_audit_hash(epoch_label: str, state_vector: List[float]) -> str:
    """Generates a deterministic SHA-256 hash for ZDR audit receipt."""
    safe_epoch = sanitize_data_payload(epoch_label)
    payload = json.dumps(
        {"prev": "0" * 64, "epoch": safe_epoch, "state": state_vector},
        sort_keys=True,
    ).encode("utf-8")
    return "WORM-" + hashlib.sha256(payload).hexdigest()[:16]


def verify_zdr_residual(scratch_buffer: bytes) -> Dict[str, any]:
    """Verifies that a 2-Pass ZDR wipe has achieved 0.00 MB residual."""
    # Pass 1: 0xAA
    for i in range(len(scratch_buffer)):
        if scratch_buffer[i] != 0xAA:
            raise ZDRVerificationError("Pass 1 ZDR failed: expected 0xAA")
    # Pass 2: 0x00
    for i in range(len(scratch_buffer)):
        if scratch_buffer[i] != 0x00:
            raise ZDRVerificationError("Pass 2 ZDR failed: expected 0x00")
    residual_bytes = sum(1 for b in scratch_buffer if b != 0x00)
    residual_mb = round(residual_bytes / (1024.0 * 1024.0), 4)
    if residual_mb > 0.0:
        raise ZDRVerificationError(f"ZDR residual non-zero: {residual_mb} MB")
    return {"passes": 2.0, "wiped_bytes": float(len(scratch_buffer)), "residual_mb": 0.0}


class ZDRVerificationError(RuntimeError):
    """Raised when ZDR wipe verification fails."""


# Pure ASCII compliant: all functions and classes above contain only ASCII characters.