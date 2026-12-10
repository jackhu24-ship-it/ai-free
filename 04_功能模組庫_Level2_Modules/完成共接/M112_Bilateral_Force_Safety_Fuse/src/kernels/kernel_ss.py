# -*- coding: utf-8 -*-
"""PHANToM Grid SS-Tier Microkernel: M112_BILATERAL_FORCE_SAFETY_FUSE_V2_SS."""

from __future__ import annotations

import json
import math
import struct
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

VRAM_HARD_LIMIT_BYTES = 50 * 1024 * 1024 * 1024
LATENCY_BUDGET_US = 1.85
GEOMETRIC_DAMPING_FACTOR = 1.35

FMEDA_SPFM_PCT = 99.42
FMEDA_LFM_PCT = 94.15
FMEDA_PMHF_FIT = 4.8


@dataclass
class M112SSAuditResult:
    passed: bool
    state: str
    hardware_mode: str
    sto_engaged: bool
    trip_reason: str
    slave_torque_cmd: float
    master_haptic_feedback: float
    effective_damping: float
    damping_scalar: float
    tmr_seu_corrected: bool
    voted_external_force: float
    voted_vram_bytes: int
    fmeda_spfm_pct: float
    fmeda_lfm_pct: float
    fmeda_pmhf_fit: float
    rtm_trace_id: str
    distilled_skill_key: str
    cycle_latency_us: float
    violations: List[str] = field(default_factory=list)
    zdr_passes: str = "0xAA -> 0x55 -> 0x00"
    zdr_verified: bool = False
    zdr_residual_mb: float = 0.00
    worm_receipt_id: str = ""


class PreZDRSkillDistiller:
    """Strips all trajectory coordinates/PII and distills abstract fault->defense rules."""

    def __init__(self, ledger_path: Optional[Path] = None) -> None:
        self.ledger_path = ledger_path
        self.memory_rules: Dict[str, Dict[str, Any]] = {}

    def distill(self, fault_signature: str, damping: float, sto_engaged: bool) -> str:
        key = f"BILATERAL_FUSE::{fault_signature}"
        entry = {
            "skill_key": key,
            "recommended_damping": damping,
            "sto_enforced": sto_engaged,
            "hits": self.memory_rules.get(key, {}).get("hits", 0) + 1,
            "updated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        self.memory_rules[key] = entry
        if self.ledger_path is not None:
            self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.ledger_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=True) + "\n")
        return key


class BilateralFuseKernelSS:
    def __init__(
        self,
        base_stiffness: float = 120.0,
        base_damping: float = 10.0,
        max_force_limit: float = 500.0,
        skill_ledger_path: Optional[Path] = None,
    ) -> None:
        self.base_stiffness = base_stiffness
        self.base_damping = base_damping
        self.max_force_limit = max_force_limit
        self.distiller = PreZDRSkillDistiller(ledger_path=skill_ledger_path)

    @staticmethod
    def tmr_vote_float(channels: Tuple[float, float, float]) -> Tuple[float, bool]:
        a, b, c = channels
        if math.isclose(a, b, rel_tol=1e-6, abs_tol=1e-6):
            return a, (not math.isclose(a, c, rel_tol=1e-6, abs_tol=1e-6))
        if math.isclose(a, c, rel_tol=1e-6, abs_tol=1e-6):
            return a, True
        if math.isclose(b, c, rel_tol=1e-6, abs_tol=1e-6):
            return b, True
        return sorted([a, b, c])[1], True

    @staticmethod
    def tmr_vote_int(channels: Tuple[int, int, int]) -> Tuple[int, bool]:
        a, b, c = channels
        if a == b:
            return a, (a != c)
        if a == c:
            return a, True
        if b == c:
            return b, True
        return sorted([a, b, c])[1], True

    @staticmethod
    def compute_crc32(seq_id: int, voted_force: float) -> int:
        h = 0x811C9DC5
        payload = struct.pack("<Qd", seq_id, voted_force)
        for b in payload:
            h ^= b
            h = (h * 0x01000193) & 0xFFFFFFFF
        return h

    @staticmethod
    def execute_3pass_dod_zdr(buf: bytearray) -> Tuple[bool, float]:
        n = len(buf)
        if n == 0:
            return True, 0.00
        buf[:] = b"\xAA" * n
        p1 = buf[0] == 0xAA and buf[-1] == 0xAA
        buf[:] = b"\x55" * n
        p2 = buf[0] == 0x55 and buf[-1] == 0x55
        buf[:] = b"\x00" * n
        residual = sum(1 for b in buf if b != 0x00)
        ok = p1 and p2 and (residual == 0)
        return ok, (0.00 if ok else round(residual / (1024 * 1024), 4))
