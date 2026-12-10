#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM Grid :: PG-MOD-88-HALLUCINATION-GUARD V3-SS Runner
Four-phase closed loop (Ingress -> Staging -> Compute -> Governance) producing
a 3-Box Decision Brief, a HUD :9091 telemetry payload and a three-domain
certificate block.
"""
from __future__ import annotations

from dataclasses import asdict
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.kernels.hallucination_guard_kernel import (
    ALIAS,
    MODULE_ID,
    VERSION,
    GuardPayload,
    GuardVerdict,
    HallucinationGuardKernel,
)
from src.kernels.three_domain_cert import ThreeDomainCertifier

OPERATOR_NAMES = [
    "cause1_plausibility_over_fact",
    "cause2_guess_reward_bias",
    "cause3_vague_familiarity",
    "audit_sources",
    "audit_numbers",
    "audit_prompt_neutrality",
    "audit_high_stakes",
    "tmr_vote",
    "fmeda_compute",
    "rtm_verify",
    "vram_fuse",
    "hil_gate",
]


class HallucinationGuardRunner:
    """Track A orchestrator for PG-MOD-88-HALLUCINATION-GUARD v3.0-SS."""

    MODULE_ID = MODULE_ID
    ALIAS = ALIAS
    VERSION = VERSION

    def __init__(self, distill_log_path: Optional[Path] = None) -> None:
        self.kernel = HallucinationGuardKernel()
        self.certifier = ThreeDomainCertifier()
        self.distill_log_path = distill_log_path or (
            Path(__file__).resolve().parents[2] / "assets" / "audit_receipts" / "distilled_skills_ss.jsonl"
        )

    def _persist_zero_pii_rule(self, verdict: GuardVerdict) -> str:
        """Persist a strictly Zero-PII rule: trap-type features + defense rules
        only. Raw prompt / candidate output / entity names never enter the log."""
        record = {
            "module_id": self.MODULE_ID,
            "alias": self.ALIAS,
            "version": self.VERSION,
            "worm_receipt": verdict.worm_receipt,
            "pii_stripped": True,
            "trap_type": verdict.trap_type,
            "verdict": verdict.verdict,
            "damping": verdict.damping_applied,
            "risk_score": verdict.risk_score,
            "causes_triggered": verdict.distilled_rule.get("causes_triggered", []),
            "defense_rules": verdict.distilled_rule.get("defense_rules", []),
            "risk_count": len(verdict.risk_flags),
        }
        self.distill_log_path.parent.mkdir(parents=True, exist_ok=True)
        with self.distill_log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
        return str(self.distill_log_path)

    def run(
        self,
        prompt: str,
        candidate_output: str,
        sources: Optional[List[str]] = None,
        entity_familiarity: Optional[float] = None,
        task_progress: float = 0.0,
        vram_used_gb: float = 1.25,
        high_stakes_override: bool = False,
        verified_numbers: Optional[List[str]] = None,
        persist_distilled: bool = False,
        execution_mode: str = "SIL_MOCK",
        hil_ack: bool = False,
    ) -> Dict[str, Any]:
        payload = GuardPayload(
            prompt=prompt,
            candidate_output=candidate_output,
            sources=sources or [],
            entity_familiarity=entity_familiarity,
            task_progress=task_progress,
            vram_used_gb=vram_used_gb,
            high_stakes_override=high_stakes_override,
            verified_numbers=verified_numbers or [],
            execution_mode=execution_mode,
            hil_ack=hil_ack,
        )
        verdict: GuardVerdict = self.kernel.evaluate(payload)
        distill_file = self._persist_zero_pii_rule(verdict) if persist_distilled else None

        three_box_brief = [
            {
                "box": 1,
                "title": "Verdict / Risk / Abstention",
                "verdict": verdict.verdict,
                "passed": verdict.passed,
                "abstain_recommended": verdict.abstain_recommended,
                "confidence": verdict.confidence,
                "risk_score": verdict.risk_score,
                "effective_risk": verdict.effective_risk,
                "damping": verdict.damping_applied,
                "trap_type": verdict.trap_type,
            },
            {
                "box": 2,
                "title": "Dual Gate / 3-Cause / 4-Check Diagnosis",
                "dual_gate": verdict.dual_gate,
                "causes": verdict.cause_breakdown,
                "risk_flags": verdict.risk_flags,
                "neutral_prompt_hint": verdict.neutral_prompt_hint,
            },
            {
                "box": 3,
                "title": "Sovereign Action / Three-Domain Cert / ZDR",
                "directive": verdict.safe_output_directive,
                "hitl_required": verdict.hitl_required,
                "sovereign_share_percent": verdict.sovereign_share_percent,
                "tmr": verdict.tmr,
                "fmeda": verdict.fmeda,
                "execution_mode": verdict.execution_mode,
                "hil_verified": verdict.hil_verified,
                "zdr_residual_mb": verdict.zdr_residual_mb,
                "worm_receipt": verdict.worm_receipt,
            },
        ]

        hud_payload = {
            "module_id": self.MODULE_ID,
            "alias": self.ALIAS,
            "version": self.VERSION,
            "verdict": verdict.verdict,
            "passed": verdict.passed,
            "confidence": verdict.confidence,
            "risk_score": verdict.risk_score,
            "hitl_required": verdict.hitl_required,
            "trap_type": verdict.trap_type,
            "damping": verdict.damping_applied,
            "vram_used_gb": vram_used_gb,
            "spfm_percent": verdict.fmeda.get("spfm_percent"),
            "lfm_percent": verdict.fmeda.get("lfm_percent"),
            "pmhf_fit": verdict.fmeda.get("pmhf_fit"),
            "zdr_residual_mb": verdict.zdr_residual_mb,
            "worm_receipt": verdict.worm_receipt,
        }

        return {
            "module_id": self.MODULE_ID,
            "alias": self.ALIAS,
            "version": self.VERSION,
            "verdict_detail": asdict(verdict),
            "three_box_brief": three_box_brief,
            "hud_telemetry_payload": hud_payload,
            "distilled_log_path": distill_file,
        }

    def certify(
        self,
        executed_tests: Optional[List[str]] = None,
        execution_mode: str = "SIL_MOCK",
        hil_ack: bool = False,
    ) -> Dict[str, Any]:
        return self.certifier.certify(
            implemented_operators=OPERATOR_NAMES,
            executed_tests=executed_tests or [],
            execution_mode=execution_mode,
            hil_ack=hil_ack,
        )
