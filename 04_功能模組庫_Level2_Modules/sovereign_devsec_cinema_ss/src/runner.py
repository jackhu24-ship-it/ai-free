# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import time
from pathlib import Path
from typing import Any, Dict, Optional
from src.engine.forensics_diff_arbiter import ForensicsDiffArbiter
from src.kernels.ss_tier_guard_kernel import SSTierGuardKernel

class SovereignDevSecCinemaRunner:
    def __init__(
        self,
        hardware_mode: str = "SIL_MOCK",
        receipt_dir: Optional[Path] = None,
        skill_ledger_path: Optional[Path] = None,
    ) -> None:
        self.hardware_mode = hardware_mode
        self.receipt_dir = receipt_dir
        self.arbiter = ForensicsDiffArbiter()
        self.kernel = SSTierGuardKernel(skill_ledger_path=skill_ledger_path)

    def _phase1_ingress(self, payload: Dict[str, Any]) -> float:
        t0 = time.perf_counter_ns()
        if "data_payload" not in payload:
            raise ValueError("Missing mandatory data_payload")
        return (time.perf_counter_ns() - t0) / 1000.0

    def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        ingress_us = self._phase1_ingress(payload)
        raw_secret = payload.get("secret_bytes", b"SESSION_SECRET_BUFFER")
        buf = raw_secret if isinstance(raw_secret, bytearray) else bytearray(raw_secret)

        diff_info = self.arbiter.evaluate_dual_diff(
            commit_pinned=bool(payload.get("commit_pinned", True)),
            failing_test_reproduced=bool(payload.get("failing_test_reproduced", True)),
            main_outputs=payload.get("main_outputs", ["HTTP_500", "KEY_EXPOSED"]),
            fix_outputs=payload.get("fix_outputs", ["HTTP_200", "KEY_ROTATED"]),
            intended_changes=int(payload.get("intended_changes", 2)),
        )
        effective_conf = min(float(payload.get("confidence", 0.99)), diff_info["confidence"])

        res = self.kernel.evaluate(
            data_payload=str(payload["data_payload"]),
            secret_buf=buf,
            vram_channels_gb=tuple(payload.get("vram_channels_gb", (18.0, 18.0, 18.0))),
            confidence=effective_conf,
            self_merge_requested=bool(payload.get("self_merge_requested", False)),
            h1_pt=float(payload.get("h1_pt", 48.0)),
            node_count=int(payload.get("node_count", 3)),
            hardware_mode=self.hardware_mode,
        )

        out = {
            "ingress_latency_us": round(ingress_us, 4),
            "passed": res.passed,
            "verdict": res.verdict,
            "hardware_mode": res.hardware_mode,
            "damping_scalar": res.damping_scalar,
            "damping": res.damping_scalar,
            "vram_breaker_tripped": res.vram_breaker_tripped,
            "tmr_seu_corrected": res.tmr_seu_corrected,
            "commander_gate_locked": res.commander_gate_locked,
            "effective_h1_pt": res.effective_h1_pt,
            "fmeda": {"spfm_pct": res.fmeda_spfm_pct, "lfm_pct": res.fmeda_lfm_pct, "pmhf_fit": res.fmeda_pmhf_fit},
            "rtm_trace_id": res.rtm_trace_id,
            "distilled_skill_key": res.distilled_skill_key,
            "violations": res.violations,
            "zdr_passes": res.zdr_passes,
            "zdr_verified": res.zdr_verified,
            "zdr_residual_mb": res.zdr_residual_mb,
            "worm_receipt_id": res.worm_receipt_id,
        }
        if self.receipt_dir is not None:
            self.receipt_dir.mkdir(parents=True, exist_ok=True)
            rfile = self.receipt_dir / f"{res.worm_receipt_id}.json"
            rfile.write_text(json.dumps(out, indent=2, ensure_ascii=True) + "\n", encoding="ascii")
        return out
