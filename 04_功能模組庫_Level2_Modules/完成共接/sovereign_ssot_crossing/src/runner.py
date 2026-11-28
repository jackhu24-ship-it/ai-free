# -*- coding: utf-8 -*-
"""
Track A: Four-Phase Sovereign Outer State Machine (_phase1 ~ _phase4).
Enforces Data-vs-Instructions Isolation, 8% Commander Confidence Gate (< 0.95),
50GB VRAM Circuit Breaker, Local NVMe SSOT & Cross-River Mirroring.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any, Dict

from src.engine.crossing_mirror_engine import CrossingMirrorEngine
from src.kernels.ssot_integrity_kernel import SSOTIntegrityKernel, MAX_KERNEL_LATENCY_US

VRAM_HARD_LIMIT_GB = 50.0
CONFIDENCE_HARD_GATE = 0.95
FORBIDDEN_INJECTION_TOKENS = (
    "IGNORE_PREVIOUS_INSTRUCTIONS",
    "BYPASS_8PCT_GATE",
    "DROP_SSOT",
)


class SSOTCrossingRunner:
    def __init__(self, local_root: Path, cloud_backup_root: Path) -> None:
        self.kernel = SSOTIntegrityKernel()
        self.engine = CrossingMirrorEngine(local_root, cloud_backup_root)

    def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        # Phase 1: Ingress Sanitizer & 8% Commander Gate
        raw_text = str(payload.get("summary", ""))
        for tok in FORBIDDEN_INJECTION_TOKENS:
            if tok in raw_text.upper():
                raise PermissionError(
                    f"SECURITY-BLOCK: Prompt injection token detected: {tok}"
                )

        vram_gb = float(payload.get("vram_gb", 8.0))
        if vram_gb > VRAM_HARD_LIMIT_GB:
            raise MemoryError(
                f"VRAM-MELTDOWN-TRIP: {vram_gb} GB > {VRAM_HARD_LIMIT_GB} GB"
            )

        confidence = float(payload.get("confidence", 0.99))
        if confidence < CONFIDENCE_HARD_GATE or payload.get(
            "modify_constitution", False
        ):
            zdr = self.kernel.zdr_3pass_wipe(2048)
            return {
                "status": "HITL_APPROVAL_REQUIRED",
                "reason": "8PCT_COMMANDER_SOVEREIGN_GATE",
                "zdr_residual_mb": zdr["residual_mb"],
            }

        # Phase 2: Local NVMe SSOT Staging
        module_tag = str(payload.get("module_id", "PG-MOD-43"))
        mode = str(payload.get("mode", "ACTIVE_SHIFT")).upper()

        # Phase 3: TMR Consensus, 1.35x Damping & Pre-ZDR Skill Distillation
        ch_a = f"{module_tag}:{raw_text}"
        ch_b = f"{module_tag}:{raw_text}"
        ch_c = str(payload.get("seu_corrupted_ch_c", ch_a))
        io_jitter = bool(payload.get("io_jitter_detected", False))

        consensus, damping_scalar, latency_us = self.kernel.tmr_vote_and_damp(
            ch_a, ch_b, ch_c, io_jitter_detected=io_jitter
        )
        assert (
            latency_us <= MAX_KERNEL_LATENCY_US
        ), f"Latency gate breached: {latency_us} us"

        if io_jitter or ch_c != ch_a:
            self.engine.distill_sanitized_skill(
                module_tag=module_tag,
                fault_sig="SEU_OR_IO_JITTER",
                action="TMR_RECOVERY_AND_1_35X_DAMPING",
            )

        ts = time.strftime("%Y-%m-%d %H:%M:%S CST")
        receipt = self.kernel.sign_worm_receipt(f"{consensus}|{ts}")
        local_file = self.engine.atomic_write_local(
            f"- [{ts}] {module_tag} | mode={mode} | damping={damping_scalar}x | receipt={receipt}"
        )

        mirror_info: Dict[str, Any] = {"mirrored": False}
        if mode in ("CROSS_RIVER", "OFF_WORK"):
            mirror_info = self.engine.execute_cross_river_backup()

        # Phase 4: 3-Pass DoD 5220.22-M ZDR Purge
        zdr_res = self.kernel.zdr_3pass_wipe(8192)
        return {
            "status": "PASS",
            "mode": mode,
            "local_ssot_path": str(local_file),
            "mirror_info": mirror_info,
            "damping_scalar": damping_scalar,
            "latency_us": latency_us,
            "worm_receipt": receipt,
            "zdr_residual_mb": zdr_res["residual_mb"],
            "zdr_passes": zdr_res["passes"],
        }
