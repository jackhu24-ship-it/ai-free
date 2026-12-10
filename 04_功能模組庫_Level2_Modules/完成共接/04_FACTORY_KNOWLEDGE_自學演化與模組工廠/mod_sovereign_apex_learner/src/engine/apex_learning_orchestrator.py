# -*- coding: utf-8 -*-
"""
PHANToM Grid - PG-MOD-103-SOVEREIGN-APEX-LEARNER
Track B1: Four-Channel Learning Orchestrator, 92/8 Sovereign Gate and Pre-ZDR Zero-PII Distiller.
Pure ASCII compliant (Section 3.4.24).
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

CONFIDENCE_FLOOR = 0.95
MAX_LOOP_DEPTH = 12
VALID_CHANNELS = frozenset(
    {
        "EXTERNAL_INGESTION",
        "GAP_SELF_BOOTSTRAP",
        "IDLE_COUNTERFACTUAL",
        "HITL_CO_LEARNING",
    }
)


class ApexLearningOrchestrator:
    """Arbitrates 92% autonomous execution vs 8% Sovereign Gate and distills sanitized skills."""

    def __init__(self, audit_dir: Path) -> None:
        self.audit_dir = Path(audit_dir)
        self.audit_dir.mkdir(parents=True, exist_ok=True)
        self.distill_ledger = self.audit_dir / "distilled_skills_ss.jsonl"

    def evaluate_sovereign_gate(
        self,
        channel: str,
        confidence: float,
        loop_depth: int,
        core_spec_mutation: bool = False,
    ) -> Dict[str, Any]:
        if channel not in VALID_CHANNELS:
            return {"route": "SOVEREIGN_8PCT_LOCK", "reason": "UNKNOWN_CHANNEL:%s" % channel}
        if core_spec_mutation:
            return {
                "route": "SOVEREIGN_8PCT_LOCK",
                "reason": "CORE_SPEC_MUTATION_REQUIRES_SOVEREIGN",
            }
        if confidence < CONFIDENCE_FLOOR:
            return {
                "route": "SOVEREIGN_8PCT_LOCK",
                "reason": "LOW_CONFIDENCE:%.3f" % confidence,
            }
        if loop_depth > MAX_LOOP_DEPTH:
            return {
                "route": "SOVEREIGN_8PCT_LOCK",
                "reason": "LOOP_DEPTH_EXCEEDED:%d" % loop_depth,
            }
        return {"route": "AUTONOMOUS_92PCT", "reason": "GATE_CLEARED"}

    def distill_pre_zdr_skill(
        self,
        channel: str,
        signature: str,
        damping_factor: float,
        regime: str,
    ) -> Optional[Dict[str, Any]]:
        """Commits a de-identified operational pattern before the ZDR physical memory wipe."""
        sanitized_sig = "".join(ch for ch in signature if ch.isalnum() or ch in ("_", "-", ":"))[:64]
        entry = {
            "ts_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "module_id": "PG-MOD-103-SOVEREIGN-APEX-LEARNER",
            "channel": channel,
            "skill_signature": "APEX::" + sanitized_sig,
            "damping_factor": damping_factor,
            "regime": regime,
            "pii_retained": False,
        }
        with open(self.distill_ledger, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry, ensure_ascii=True) + "\n")
        return entry
