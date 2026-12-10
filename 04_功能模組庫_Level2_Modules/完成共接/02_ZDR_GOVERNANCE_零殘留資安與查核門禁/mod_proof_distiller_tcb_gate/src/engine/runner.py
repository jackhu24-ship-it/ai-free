"""
PG-MOD-87-PROOF-DISTILLER :: Track A Four-Phase State Machine Runner
Orchestrates:
  Phase 1: Spec Baseline & Ingress Lock
  Phase 2: Track B Deterministic TCB Verification & DAG Compression
  Phase 3: 3-Box Cognitive Decision Brief & 8% Sovereign HITL Gate
  Phase 4: Pre-ZDR Zero-PII Rule Distillation, 3-Pass ZDR Wipe, WORM Receipt
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

# Ensure sibling kernel import works regardless of working directory
_SRC_ROOT = Path(__file__).resolve().parents[1]
if str(_SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(_SRC_ROOT))

from kernels.tcb_proof_kernel import (
    CONFIDENCE_HITL_THRESHOLD,
    TCBVerdict,
    execute_3pass_zdr_wipe,
    run_tcb_audit,
    sha256_canonical,
)


@dataclass
class ThreeBoxBrief:
    box1_spec_and_axioms: Dict[str, Any]
    box2_key_lemmas_and_compression: Dict[str, Any]
    box3_verdict_and_hitl_action: Dict[str, Any]


@dataclass
class ProofDistillerResult:
    module_id: str
    status: str  # PASS_AUTO_APPROVED | HITL_APPROVAL_REQUIRED_8PCT_GATE | HARD_STOP_VRAM_FUSE
    verdict: TCBVerdict
    three_box_brief: ThreeBoxBrief
    distilled_rule: Dict[str, Any]
    zdr_residual_mb: float
    worm_receipt: str
    latency_ms: float
    hud_telemetry_payload: Dict[str, Any] = field(default_factory=dict)


class ProofDistillerTCBRunner:
    MODULE_ID = "PG-MOD-87-PROOF-DISTILLER"
    VERSION = "v2.0-SS"

    def __init__(self, receipts_dir: Optional[Path] = None) -> None:
        self.receipts_dir = receipts_dir

    def execute(
        self,
        task_name: str,
        spec_text: str,
        proof_text: str,
        expected_spec_sha256: Optional[str] = None,
        proof_steps: Optional[List[Dict[str, Any]]] = None,
        allowed_axioms: Optional[Set[str]] = None,
        type_contract: Optional[Dict[str, Any]] = None,
        candidate_output: Optional[Dict[str, Any]] = None,
        current_vram_gb: float = 1.29,
        smt_counterexample: str = "UNSAT",
        external_confidence: float = 0.99,
        persist_receipt: bool = False,
    ) -> ProofDistillerResult:
        t0 = time.perf_counter()

        # Sensitive working buffers held only inside execution scope
        sensitive_buffers = [
            bytearray(spec_text.encode("utf-8")),
            bytearray(proof_text.encode("utf-8")),
        ]

        # Phase 1: Spec Baseline Fingerprint
        spec_sha = sha256_canonical(spec_text)

        # Phase 2: Deterministic TCB Audit & DAG Compression
        verdict = run_tcb_audit(
            spec_text=spec_text,
            proof_text=proof_text,
            expected_spec_sha256=expected_spec_sha256,
            proof_steps=proof_steps,
            allowed_axioms=allowed_axioms,
            type_contract=type_contract,
            candidate_output=candidate_output,
            current_vram_gb=current_vram_gb,
            smt_counterexample=smt_counterexample,
            external_confidence=external_confidence,
        )

        # Phase 3: 3-Box Cognitive Compression & 8% Sovereign HITL Gate
        if verdict.vram_fuse_tripped:
            status = "HARD_STOP_VRAM_FUSE"
            action = "EMERGENCY_HALT_RELEASE_VRAM"
        elif (not verdict.passed) or (verdict.confidence < CONFIDENCE_HITL_THRESHOLD):
            status = "HITL_APPROVAL_REQUIRED_8PCT_GATE"
            action = "PRESENT_3BOX_TO_COMMANDER_FOR_FINAL_RULING"
        else:
            status = "PASS_AUTO_APPROVED"
            action = "CLEARED_BY_TCB_KERNEL_92PCT_AUTONOMY"

        brief = ThreeBoxBrief(
            box1_spec_and_axioms={
                "task": task_name,
                "spec_sha256_prefix": spec_sha[:16],
                "baseline_locked": verdict.baseline_locked,
                "axiom_footprint": verdict.axiom_footprint,
                "unauthorized_axioms": verdict.unauthorized_axioms,
            },
            box2_key_lemmas_and_compression={
                "raw_step_count": verdict.raw_step_count,
                "key_lemmas": verdict.key_lemmas,
                "compression_ratio": verdict.compression_ratio,
                "has_cycle": verdict.has_cycle,
            },
            box3_verdict_and_hitl_action={
                "status": status,
                "confidence": verdict.confidence,
                "damping_applied": verdict.damping_applied,
                "reasons": verdict.reasons,
                "recommended_action": action,
            },
        )

        # Phase 4A: Pre-ZDR Zero-PII Rule Distillation (no raw proof or secrets stored)
        distilled_rule = {
            "pii_stripped": True,
            "module_id": self.MODULE_ID,
            "pattern_class": "CLEAN_TCB_PASS" if verdict.passed else "TCB_INTERCEPTED",
            "violation_tags": [r.split(":")[0] for r in verdict.reasons],
            "compression_ratio": verdict.compression_ratio,
            "damping_factor": verdict.damping_applied,
        }

        # Phase 4B: Real 3-Pass DoD ZDR Wipe (0xAA -> 0x55 -> 0x00)
        zdr_residual_mb = execute_3pass_zdr_wipe(sensitive_buffers)

        latency_ms = round((time.perf_counter() - t0) * 1000.0, 3)

        worm_material = json.dumps(
            {
                "module": self.MODULE_ID,
                "task": task_name,
                "spec_sha": spec_sha,
                "status": status,
                "zdr_residual_mb": zdr_residual_mb,
                "reasons": verdict.reasons,
            },
            sort_keys=True,
        )
        worm_hash = hashlib.sha256(worm_material.encode("utf-8")).hexdigest()[:16].upper()
        worm_receipt = f"WORM-PG87-{worm_hash}"

        hud_payload = {
            "module_id": self.MODULE_ID,
            "status": status,
            "confidence": verdict.confidence,
            "compression_ratio": verdict.compression_ratio,
            "zdr_residual_mb": zdr_residual_mb,
            "worm_receipt": worm_receipt,
            "three_box_brief": asdict(brief),
        }

        if persist_receipt and self.receipts_dir is not None:
            self.receipts_dir.mkdir(parents=True, exist_ok=True)
            receipt_file = self.receipts_dir / f"{worm_receipt}.json"
            receipt_file.write_text(
                json.dumps(hud_payload, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )

        return ProofDistillerResult(
            module_id=self.MODULE_ID,
            status=status,
            verdict=verdict,
            three_box_brief=brief,
            distilled_rule=distilled_rule,
            zdr_residual_mb=zdr_residual_mb,
            worm_receipt=worm_receipt,
            latency_ms=latency_ms,
            hud_telemetry_payload=hud_payload,
        )
