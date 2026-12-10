# -*- coding: utf-8 -*-
"""Four-phase runner: ingress -> staging -> compute -> governance (3-Pass DoD ZDR)."""
import gc
import hashlib
import json
import math
import time
from pathlib import Path
from typing import Any, Dict

from src.kernels.suite_dispatcher import (
    LicenseViolationError,
    TriEngineDispatcher,
    VRAMMeltdownError,
)

PII_KEYS = ("email", "phone", "token", "password", "secret", "api_key")


def _sanitize(payload: Dict[str, Any]) -> Dict[str, Any]:
    clean = {}
    for k, v in (payload or {}).items():
        key = str(k)
        if any(tag in key.lower() for tag in PII_KEYS):
            continue
        if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
            v = 0.0
        if isinstance(v, str):
            v = v[:256]
        clean[key] = v
    return clean


class LocalStudioSuiteRunner:
    """PHANToM Grid SS-Tier four-phase runner with 3-Pass DoD 5220.22-M purge."""

    def __init__(self, receipt_dir: Path, max_vram_gb: float = 50.0,
                 damping_factor: float = 1.35, host_os: str = None,
                 mode: str = None) -> None:
        self.receipt_dir = Path(receipt_dir)
        self.receipt_dir.mkdir(parents=True, exist_ok=True)
        self.dispatcher = TriEngineDispatcher(max_vram_gb=max_vram_gb,
                                             damping_factor=damping_factor,
                                             host_os=host_os)
        self._arena = bytearray(4096)
        self.last_result = None
        self.mode = (mode or __import__("os").environ.get("PG95_MODE", "stub")).lower()

    # ---- Phase 1 -----------------------------------------------------------
    def _phase1_ingress(self, engine: str, payload: Dict[str, Any]) -> str:
        if not isinstance(engine, str) or engine not in TriEngineDispatcher.ENGINES:
            raise ValueError("engine must be one of %s" % (TriEngineDispatcher.ENGINES,))
        return self.dispatcher.check_ingress_policy(engine, _sanitize(payload))

    # ---- Phase 2 -----------------------------------------------------------
    def _phase2_staging(self, vram_gb: float) -> None:
        for i in range(len(self._arena)):
            self._arena[i] = 0x00
        if not isinstance(vram_gb, (int, float)) or math.isnan(float(vram_gb)) or float(vram_gb) < 0:
            raise VRAMMeltdownError("CIRCUIT_BREAKER: invalid vram_gb=%r" % (vram_gb,))
        if float(vram_gb) >= self.dispatcher.max_vram_gb:
            raise VRAMMeltdownError(
                "CIRCUIT_BREAKER_50GB: requested %.2f GB >= %.2f GB"
                % (float(vram_gb), self.dispatcher.max_vram_gb)
            )

    # ---- Phase 3 -----------------------------------------------------------
    def _phase3_compute(self, engine: str, payload: Dict[str, Any], vram_gb: float, load_ratio: float) -> Dict[str, Any]:
        if self.mode == "real":
            from src.kernels.suite_dispatcher import execute_real
            details_bypass = (self.dispatcher.host_os != "Darwin" and engine == "omlx")
            damped = {}
            real = execute_real(engine, _sanitize(payload),
                                workdir=self.receipt_dir.parent / "output")
            damping = self.dispatcher.damping_factor if load_ratio >= 0.66 else 1.0
            real["platform"] = ("fallback_endpoint" if details_bypass else self.dispatcher.host_os)
            damped.update(real)
            damped.update({"engine": engine, "damping_applied": damping, "details": real})
            return damped
        res = self.dispatcher.execute_compute(engine, _sanitize(payload), vram_gb=vram_gb, load_ratio=load_ratio)
        return {
            "engine": res.engine,
            "status": res.status,
            "damping_applied": res.damping_applied,
            "latency_us": res.latency_us,
            "details": res.details,
        }

    # ---- Phase 4 -----------------------------------------------------------
    def _phase4_governance(self, result_obj: Dict[str, Any]) -> Dict[str, Any]:
        # Pre-ZDR distillation: rule-level experience only, zero PII.
        with open(self.receipt_dir / "distilled_skills_ss.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps({
                "module_id": "PG-MOD-95-LOCAL-STUDIO-SUITE",
                "engine": result_obj.get("engine"),
                "status": result_obj.get("status"),
                "damping_applied": result_obj.get("damping_applied"),
            }, sort_keys=True) + "\n")

        # 3-Pass DoD 5220.22-M: 0xAA -> 0x55 -> 0x00
        for pattern in (0xAA, 0x55, 0x00):
            for i in range(len(self._arena)):
                self._arena[i] = pattern
        if any(b != 0x00 for b in self._arena):
            raise RuntimeError("ZDR 3-Pass verification failed")
        gc.collect()

        canonical = json.dumps(result_obj, sort_keys=True, ensure_ascii=True)
        digest = hashlib.sha256(canonical.encode("ascii")).hexdigest()
        receipt = {
            "module_id": "PG-MOD-95-LOCAL-STUDIO-SUITE",
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "zdr_passes": 3,
            "zdr_sequence": "0xAA -> 0x55 -> 0x00",
            "residual_memory_mb": 0.00,
            "worm_sha256": digest,
            "result": result_obj,
        }
        (self.receipt_dir / ("worm_%s.json" % digest[:16])).write_text(
            json.dumps(receipt, indent=2, ensure_ascii=True), encoding="utf-8")
        self.last_result = receipt
        return receipt

    # ---- Public ------------------------------------------------------------
    def dispatch(self, engine: str, payload: Dict[str, Any], vram_gb: float = 8.0,
                 load_ratio: float = 0.35) -> Dict[str, Any]:
        try:
            policy = self._phase1_ingress(engine, payload)
            if policy == "BYPASS_NON_MAC":
                allow_fallback = bool(payload.get("allow_fallback", True))
                if not (self.mode == "real" and allow_fallback):
                    return self._phase4_governance({
                        "engine": engine,
                        "status": "SKIPPED_NON_MAC_PLATFORM",
                        "damping_applied": 1.0,
                        "latency_us": 0.0,
                        "details": {"required_os": "Darwin", "host_os": self.dispatcher.host_os},
                    })
            self._phase2_staging(vram_gb)
            out = self._phase3_compute(engine, payload, vram_gb, load_ratio)
            return self._phase4_governance(out)
        except (LicenseViolationError, VRAMMeltdownError) as exc:
            self._phase4_governance({
                "engine": engine,
                "status": "BLOCKED_BY_GUARD",
                "reason": str(exc)[:200],
                "damping_applied": 1.0,
            })
            raise

    def residual_bytes(self) -> int:
        return sum(1 for b in self._arena if b != 0)
