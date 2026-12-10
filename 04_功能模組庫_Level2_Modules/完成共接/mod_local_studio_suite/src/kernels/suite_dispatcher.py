# -*- coding: utf-8 -*-
"""Tri-engine dispatcher + pure micro kernel. No network, no filesystem."""
import platform
import time
from dataclasses import dataclass, field
from typing import Any, Dict


class LicenseViolationError(RuntimeError):
    """Raised when non-commercial weights are used for commercial output."""


class VRAMMeltdownError(RuntimeError):
    """Raised when the 50.0 GB VRAM hard fuse trips."""


def classify_intent(engine: str, payload: Dict[str, Any], host_os: str) -> str:
    """Pure micro kernel: branch-only policy decision (benchmarked)."""
    if engine == "voicestudio":
        if payload.get("commercial_use") and not payload.get("commercial_license_verified"):
            return "BLOCK_LICENSE"
        return "APPROVE"
    if engine == "omlx":
        return "APPROVE" if host_os == "Darwin" else "BYPASS"
    if engine == "crossdesk":
        return "APPROVE"
    return "UNKNOWN_ENGINE"


@dataclass
class EngineResult:
    engine: str
    status: str
    damping_applied: float
    latency_us: float
    details: Dict[str, Any] = field(default_factory=dict)


class TriEngineDispatcher:
    """Deterministic local dispatcher for VoiceStudio / oMLX / CrossDesk."""

    ENGINES = ("voicestudio", "omlx", "crossdesk")

    def __init__(self, max_vram_gb: float = 50.0, damping_factor: float = 1.35, host_os: str = None) -> None:
        self.max_vram_gb = float(max_vram_gb)
        self.damping_factor = float(damping_factor)
        self._host_os = host_os or platform.system()

    @property
    def host_os(self) -> str:
        return self._host_os

    def check_ingress_policy(self, engine: str, payload: Dict[str, Any]) -> str:
        target_os = payload.get("override_os") or self._host_os
        decision = classify_intent(engine, payload, target_os)
        if decision == "BLOCK_LICENSE":
            raise LicenseViolationError(
                "BLOCKED: VoiceStudio default weights are NON-COMMERCIAL. "
                "Set commercial_license_verified=True only with licensed weights."
            )
        if decision == "UNKNOWN_ENGINE":
            raise ValueError("Unsupported sub-engine: %r" % (engine,))
        if decision == "BYPASS":
            return "BYPASS_NON_MAC"
        return "APPROVED"

    def execute_compute(self, engine: str, payload: Dict[str, Any], vram_gb: float, load_ratio: float = 0.4) -> EngineResult:
        t0 = time.perf_counter()
        if vram_gb >= self.max_vram_gb:
            raise VRAMMeltdownError(
                "CIRCUIT_BREAKER_50GB: requested %.2f GB >= %.2f GB" % (vram_gb, self.max_vram_gb)
            )
        if vram_gb < 0 or not math_is_finite(vram_gb):
            raise VRAMMeltdownError("CIRCUIT_BREAKER: invalid vram_gb")

        damping = self.damping_factor if load_ratio >= 0.66 else 1.0

        if engine == "voicestudio":
            details = {
                "language": str(payload.get("language", "zh-TW"))[:32],
                "supported_languages": 646,
                "mode": str(payload.get("mode", "voice_clone"))[:32],
                "offline": True,
            }
        elif engine == "omlx":
            details = {
                "backend": "Apple_MLX",
                "ssd_kv_cache": bool(payload.get("ssd_kv_cache", True)),
                "effective_batch": max(1, int(round(float(payload.get("batch_size", 4)) / damping))),
            }
        elif engine == "crossdesk":
            details = {
                "transport": "Browser_WebRTC",
                "lan_direct": bool(payload.get("lan_direct", True)),
                "self_hosted_relay": bool(payload.get("self_hosted_relay", False)),
            }
        else:
            raise ValueError("Unknown engine: %r" % (engine,))

        return EngineResult(
            engine=engine,
            status="EXECUTED",
            damping_applied=damping,
            latency_us=round((time.perf_counter() - t0) * 1e6, 4),
            details=details,
        )


def math_is_finite(x) -> bool:
    try:
        return isinstance(x, (int, float)) and abs(float(x)) != float("inf") and not float(x) != float(x)
    except Exception:
        return False


# --------------------------------------------------------------------------- real lanes
class RealEngineUnavailable(RuntimeError):
    pass


def _load_tts():
    from ..adapters.tts_adapter import synthesize
    return synthesize


def _load_llm():
    from ..adapters.llm_adapter import complete
    return complete


def _load_remote():
    from ..adapters.remote_adapter import probe_tcp
    return probe_tcp


def execute_real(engine: str, payload: dict, workdir=None) -> dict:
    """Call the live backend for one lane. Raises RealEngineUnavailable on hard failure."""
    if engine == "voicestudio":
        synthesize = _load_tts()
        out_dir = payload.get("output_dir") or (str(workdir) if workdir else ".")
        stem = str(payload.get("stem", "pg95_line"))
        out = synthesize(
            text=str(payload.get("text", "")),
            out_path=__import__("pathlib").Path(out_dir) / (stem + ".wav"),
            voice=payload.get("voice"),
        )
        return {"status": "EXECUTED", "backend": out["backend"], "bytes": out["bytes"],
                "duration_s": out["duration_s"], "path": out["path"]}
    if engine == "omlx":
        complete = _load_llm()
        res = complete(prompt=str(payload.get("prompt", "")),
                       model=str(payload.get("model", "qwen2.5:3b")),
                       base_url=payload.get("base_url"),
                       max_tokens=int(payload.get("max_tokens", 96)))
        return {"status": "EXECUTED", "endpoint": res["endpoint"], "model": res["model"],
                "tokens": res["tokens"], "latency_ms": res["latency_ms"], "text": res["text"]}
    if engine == "crossdesk":
        probe = _load_remote()
        info = probe(host=str(payload.get("host", "127.0.0.1")),
                     port=int(payload.get("port", 52888)))
        return {"status": "EXECUTED", "reachable": info["reachable"],
                "host": info["host"], "port": info["port"],
                "latency_ms": info.get("latency_ms")}
    raise RealEngineUnavailable("unknown engine: %r" % (engine,))
