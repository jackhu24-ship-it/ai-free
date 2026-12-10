# -*- coding: utf-8 -*-
"""
PHANToM Grid :: MOD_ANALOG_FEEDBACK_STABILIZER_V2_SS
analog_feedback_kernel.py -- Physics micro-kernel (Track B).

What this kernel genuinely computes:
- Q-point bias headroom and clipping events against the 0..Vcc rails
- Miller-effect effective capacitance and the GBW / closed-loop trade-off
- Two-pole loop-gain phase margin (PM) solved numerically at unity gain
- 33% / 66% critic checkpoints with 1.35x damping when PM or bias is unsafe
- Pre-ZDR sanitized rule distillation
- 3-Pass DoD 5220.22-M overwrite (0xAA -> 0x55 -> 0x00) over REGISTERED buffers

What it refuses to fake:
- VRAM is measured (NVML / nvidia-smi) or reported UNMEASURED, never invented
- ZDR residual is counted byte by byte after the wipe
- HIL_PHYSICAL requires a real measurement source; it will not synthesize data
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import struct
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

_SRC = Path(__file__).resolve().parent
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from zdr_audit import VramProbe, ZdrVault, guard_finite  # noqa: E402

REQUIRED_KEYS = (
    "vcc",
    "v_bias",
    "open_loop_gain_db",
    "gbw_hz",
    "feedback_beta",
    "miller_cap_pf",
)


class AnalogSpecError(ValueError):
    """Phase 1 ingress rejection."""


class AnalogHilError(RuntimeError):
    """HIL mode requested without a physical measurement source."""


@dataclass
class AnalogSpec:
    vcc: float
    v_bias: float
    open_loop_gain_db: float
    gbw_hz: float
    feedback_beta: float
    miller_cap_pf: float
    second_pole_hz: Optional[float] = None
    required_pm_deg: float = 45.0
    load_cap_pf: float = 20.0

    @classmethod
    def from_dict(cls, raw: Dict[str, Any]) -> "AnalogSpec":
        missing = [k for k in REQUIRED_KEYS if k not in raw]
        if missing:
            raise AnalogSpecError(f"[PHASE1-ERR] missing keys: {missing}")
        numeric: Dict[str, float] = {}
        for key in REQUIRED_KEYS:
            value = raw[key]
            if isinstance(value, bool):
                raise AnalogSpecError(f"[PHASE1-ERR] {key} must be numeric, got bool")
            try:
                guard_finite([value], key)
            except ValueError as exc:
                raise AnalogSpecError(f"[PHASE1-ERR] {exc}") from exc
            numeric[key] = float(value)
        for key in ("second_pole_hz", "required_pm_deg", "load_cap_pf"):
            if key not in raw:
                continue
            value = raw[key]
            if value is None:
                numeric.pop(key, None)
                continue
            if isinstance(value, bool):
                raise AnalogSpecError(f"[PHASE1-ERR] {key} must be numeric, got bool")
            try:
                guard_finite([value], key)
            except ValueError as exc:
                raise AnalogSpecError(f"[PHASE1-ERR] {exc}") from exc
            numeric[key] = float(value)

        if numeric["vcc"] <= 0.0:
            raise AnalogSpecError("[PHASE1-ERR] vcc must be > 0")
        if numeric["gbw_hz"] <= 0.0:
            raise AnalogSpecError("[PHASE1-ERR] gbw_hz must be > 0")
        if numeric["miller_cap_pf"] < 0.0:
            raise AnalogSpecError("[PHASE1-ERR] miller_cap_pf must be >= 0")
        if not (0.0 < numeric["feedback_beta"] <= 1.0):
            raise AnalogSpecError("[PHASE1-ERR] feedback_beta must be in (0, 1]")
        if not (0.0 < numeric["v_bias"] < numeric["vcc"]):
            raise AnalogSpecError("[PHASE1-ERR] v_bias must sit strictly inside (0, vcc)")
        if numeric.get("required_pm_deg", 45.0) <= 0.0:
            raise AnalogSpecError("[PHASE1-ERR] required_pm_deg must be > 0")

        allowed = set(cls.__dataclass_fields__)  # type: ignore[attr-defined]
        return cls(**{k: v for k, v in numeric.items() if k in allowed})


@dataclass
class AnalogResult:
    mode: str
    closed_loop_gain: float
    open_loop_gain: float
    loop_gain_dc: float
    estimated_bandwidth_hz: float
    unity_gain_hz: float
    phase_margin_deg: float
    dominant_pole_hz: float
    second_pole_hz: float
    miller_multiplier: float
    effective_miller_cap_pf: float
    damping_applied: float
    damping_reasons: List[str]
    q_point_warning: bool
    q_point_margin_v: float
    clipping_events: int
    output_samples: List[float]
    checkpoints: List[Dict[str, Any]] = field(default_factory=list)

    def as_dict(self) -> Dict[str, Any]:
        return {
            "mode": self.mode,
            "closed_loop_gain": self.closed_loop_gain,
            "open_loop_gain": self.open_loop_gain,
            "loop_gain_dc": self.loop_gain_dc,
            "estimated_bandwidth_hz": self.estimated_bandwidth_hz,
            "unity_gain_hz": self.unity_gain_hz,
            "phase_margin_deg": self.phase_margin_deg,
            "dominant_pole_hz": self.dominant_pole_hz,
            "second_pole_hz": self.second_pole_hz,
            "miller_multiplier": self.miller_multiplier,
            "effective_miller_cap_pf": self.effective_miller_cap_pf,
            "damping_applied": self.damping_applied,
            "damping_reasons": self.damping_reasons,
            "q_point_warning": self.q_point_warning,
            "q_point_margin_v": self.q_point_margin_v,
            "clipping_events": self.clipping_events,
            "output_samples": self.output_samples,
            "checkpoints": self.checkpoints,
        }


class AnalogFeedbackStabilizerSS:
    def __init__(
        self,
        vram_limit_gb: float = 50.0,
        damping_factor: float = 1.35,
        zdr_passes: int = 3,
        mode: str = "SIL_MOCK",
        skill_log_path: Optional[str | Path] = None,
        vault: Optional[ZdrVault] = None,
        vram_probe: Optional[VramProbe] = None,
    ) -> None:
        if mode not in {"SIL_MOCK", "HIL_PHYSICAL"}:
            raise ValueError("mode must be SIL_MOCK or HIL_PHYSICAL")
        if zdr_passes not in (2, 3):
            raise ValueError("zdr_passes must be 2 or 3")
        self.vram_limit_gb = float(vram_limit_gb)
        self.damping_factor = float(damping_factor)
        self.zdr_passes = int(zdr_passes)
        self.mode = mode
        self.vault = vault or ZdrVault()
        self.vram = vram_probe or VramProbe(self.vram_limit_gb)
        self.skill_log_path = Path(
            skill_log_path
            or (Path(__file__).resolve().parent.parent / "distilled_skills_ss.jsonl")
        )
        self._scratchpad = self.vault.allocate(4096)

    # -- Phase 1 ---------------------------------------------------------
    def phase1_ingress(self, raw: Dict[str, Any]) -> AnalogSpec:
        spec = AnalogSpec.from_dict(raw)
        if spec.v_bias <= 0.15 * spec.vcc or spec.v_bias >= 0.85 * spec.vcc:
            spec.required_pm_deg = max(spec.required_pm_deg, 60.0)
        return spec

    # -- Phase 2 ---------------------------------------------------------
    def phase2_staging(self) -> Dict[str, Any]:
        snap = self.vram.assert_below_limit()
        self._scratchpad[:] = b"\x00" * len(self._scratchpad)
        return snap

    # -- physics ---------------------------------------------------------
    @staticmethod
    def _unity_gain_frequency(t0: float, p1: float, p2: float) -> float:
        """Solve |T(f)| = 1 by bisection in log space."""

        def magnitude(f: float) -> float:
            return t0 / math.sqrt(1.0 + (f / p1) ** 2) / math.sqrt(1.0 + (f / p2) ** 2)

        low = 1e-3
        high = max(p1, p2) * 1e6
        if magnitude(high) > 1.0:
            return high
        for _ in range(200):
            mid = math.sqrt(low * high)
            if magnitude(mid) > 1.0:
                low = mid
            else:
                high = mid
        return math.sqrt(low * high)

    def _analyse(self, spec: AnalogSpec) -> Tuple[float, float, float, float, float, float, List[str]]:
        a0 = 10.0 ** (spec.open_loop_gain_db / 20.0)
        t0 = a0 * spec.feedback_beta
        closed_loop = a0 / (1.0 + t0)
        # Dominant pole from the GBW definition: GBW = A0 * f_p1
        f_p1 = spec.gbw_hz / a0
        # Pole splitting: the second pole is pushed out by the Miller product
        miller_mult = 1.0 + a0
        eff_cm = spec.miller_cap_pf * miller_mult
        f_p2 = spec.second_pole_hz if spec.second_pole_hz else max(spec.gbw_hz, 1.0)

        f_u = self._unity_gain_frequency(t0, f_p1, f_p2)
        phase_shift = math.degrees(math.atan(f_u / f_p1) + math.atan(f_u / f_p2))
        pm = 180.0 - phase_shift
        bw = spec.gbw_hz / max(1.0, closed_loop)

        reasons: List[str] = []
        if pm < spec.required_pm_deg:
            reasons.append(f"PM {pm:.2f}deg < required {spec.required_pm_deg:.1f}deg")
        if eff_cm > 250.0:
            reasons.append(f"Miller load {eff_cm:.1f}pF > 250pF")
        if spec.v_bias <= 0.15 * spec.vcc or spec.v_bias >= 0.85 * spec.vcc:
            reasons.append("Q-point within 15% of rail")
        return closed_loop, a0, t0, f_p1, f_p2, f_u, pm, bw, miller_mult, eff_cm, reasons  # type: ignore[return-value]

    def phase3_compute(self, samples: Sequence[float], spec: AnalogSpec) -> AnalogResult:
        if not samples:
            raise ValueError("[PHASE1-ERR] samples must not be empty")
        guard_finite(list(samples), "sample")

        (
            closed_loop,
            a0,
            t0,
            f_p1,
            f_p2,
            f_u,
            pm,
            bw,
            miller_mult,
            eff_cm,
            reasons,
        ) = self._analyse(spec)

        head_low = spec.v_bias
        head_high = spec.vcc - spec.v_bias
        safe_swing = max(0.0, min(head_low, head_high))
        q_margin = safe_swing

        damping = 1.0
        checkpoints: List[Dict[str, Any]] = []
        n = len(samples)
        gain = closed_loop
        for ratio in (0.33, 0.66):
            idx = min(n - 1, max(0, int(n * ratio)))
            overdrive = abs(gain * float(samples[idx]))
            triggered = bool(reasons) or overdrive > safe_swing
            if triggered:
                damping = self.damping_factor
            checkpoints.append(
                {
                    "ratio": ratio,
                    "index": idx,
                    "sample": round(float(samples[idx]), 6),
                    "overdrive_v": round(overdrive, 6),
                    "triggered": triggered,
                    "damping": damping,
                }
            )

        # Closed-loop gain applied to the input deviation, then rail-clipped.
        # Damping only compresses the portion that exceeds the bias headroom.
        clipping = 0
        output: List[float] = []
        for x in samples:
            wanted = gain * float(x)
            magnitude = abs(wanted)
            if magnitude > safe_swing:
                excess = magnitude - safe_swing
                if safe_swing > 0.0:
                    compressed = excess / (1.0 + (excess / safe_swing) * (damping - 1.0))
                else:
                    compressed = 0.0
                magnitude = safe_swing + compressed
            signed = math.copysign(magnitude, wanted) if wanted != 0.0 else 0.0
            absolute = spec.v_bias + signed
            if absolute <= 0.0 or absolute >= spec.vcc:
                clipping += 1
                absolute = min(spec.vcc, max(0.0, absolute))
            output.append(round(absolute, 6))

        q_warning = q_margin < 0.15 * spec.vcc

        return AnalogResult(
            mode=self.mode,
            closed_loop_gain=round(closed_loop, 4),
            open_loop_gain=round(a0, 2),
            loop_gain_dc=round(t0, 4),
            estimated_bandwidth_hz=round(bw, 2),
            unity_gain_hz=round(f_u, 2),
            phase_margin_deg=round(pm, 2),
            dominant_pole_hz=round(f_p1, 4),
            second_pole_hz=round(f_p2, 2),
            miller_multiplier=round(miller_mult, 2),
            effective_miller_cap_pf=round(eff_cm, 2),
            damping_applied=damping,
            damping_reasons=reasons,
            q_point_warning=q_warning,
            q_point_margin_v=round(q_margin, 6),
            clipping_events=clipping,
            output_samples=output,
            checkpoints=checkpoints,
        )

    # -- Pre-ZDR distiller ----------------------------------------------
    @staticmethod
    def _sanitize(rule: Dict[str, Any]) -> Dict[str, Any]:
        banned = ("path", "user", "name", "customer", "email", "host", "serial")
        return {k: v for k, v in rule.items() if not any(b in k.lower() for b in banned)}

    def pre_zdr_distill(self, spec: AnalogSpec, result: AnalogResult) -> Dict[str, Any]:
        transient = result.clipping_events > 0
        rule = {
            "ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "module": "MOD_ANALOG_FEEDBACK_STABILIZER_V2_SS",
            "pm_bucket_deg": int(result.phase_margin_deg // 10) * 10,
            "beta_bucket": round(spec.feedback_beta, 2),
            "miller_bucket_pf": int(result.effective_miller_cap_pf // 50) * 50,
            "recommended_damping": result.damping_applied,
            "q_point_safe": not result.q_point_warning,
            "pii_stripped": True,
            "transient_only": bool(transient),
        }
        safe = self._sanitize(rule)
        self.skill_log_path.parent.mkdir(parents=True, exist_ok=True)
        with self.skill_log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(safe, ensure_ascii=False, sort_keys=True) + "\n")
        return safe

    # -- Phase 4 ---------------------------------------------------------
    @staticmethod
    def _floats_to_bytes(values: Sequence[float]) -> bytearray:
        buf = bytearray(len(values) * 8)
        for i, v in enumerate(values):
            struct.pack_into("<d", buf, i * 8, float(v))
        return buf

    def phase4_governance(self, spec: AnalogSpec, result: AnalogResult) -> Dict[str, Any]:
        distilled = self.pre_zdr_distill(spec, result)

        sample_buf = self.vault.register(self._floats_to_bytes([spec.vcc, spec.v_bias, spec.open_loop_gain_db]))
        out_buf = self.vault.register(self._floats_to_bytes(result.output_samples))

        patterns = [0xAA, 0x55, 0x00][-self.zdr_passes:]
        report = self.vault.wipe(result.as_dict(), passes=self.zdr_passes)
        payload = json.dumps(result.as_dict(), sort_keys=True, separators=(",", ":")).encode("utf-8")
        return {
            "result": result.as_dict(),
            "distilled_rule": distilled,
            "zdr_passes": [hex(p) for p in patterns],
            "zdr": report.as_dict(),
            "zdr_residual_mb": report.residual_mb,
            "worm_sha256": hashlib.sha256(payload).hexdigest(),
            "buffers_registered": report.buffers,
            "vram": self.vram.snapshot(),
            "sample_buf_ref": sample_buf is not None,
            "out_buf_ref": out_buf is not None,
        }

    # -- orchestration ---------------------------------------------------
    def run(
        self,
        raw_spec: Dict[str, Any],
        samples: Optional[Sequence[float]] = None,
        measurement_source: Optional[Callable[[], Sequence[float]]] = None,
    ) -> Dict[str, Any]:
        spec = self.phase1_ingress(raw_spec)
        vram_snap = self.phase2_staging()

        if self.mode == "HIL_PHYSICAL":
            if measurement_source is None:
                raise AnalogHilError(
                    "HIL_PHYSICAL requires measurement_source; refusing to synthesize physical data"
                )
            samples = measurement_source()
        if samples is None:
            raise ValueError("SIL_MOCK requires samples")

        result = self.phase3_compute(samples, spec)
        out = self.phase4_governance(spec, result)
        out["vram_staging"] = vram_snap
        return out
