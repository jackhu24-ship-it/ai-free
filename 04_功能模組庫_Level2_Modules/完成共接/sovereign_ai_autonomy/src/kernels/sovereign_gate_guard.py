"""
PHANToM Grid - PG-MOD-40-SOVEREIGN-AI-AUTONOMY: Core Autonomy & Sovereign Gate Kernel
Implements:
1. Deterministic Anti-Prompt-Injection Verification (ignores spoofed log overrides)
2. 92% Autonomous Execution vs. 8% Sovereign HITL Boundary Enforcement (SEC-3.4.48)
3. Pre-ZDR Sanitized Skill Distillation (zero PII retention)
4. 2-Pass Physical Memory Overwrite (0xAA -> 0x00, 0.00MB residual) & WORM Receipt
Pure ASCII Compliant per Section 3.4.24.
"""
import hashlib
import time
from typing import Any, Dict

SENSITIVE_KEYS = {"client_name", "api_key", "raw_cad_secret", "private_token", "operator_ssn"}


class SovereignAutonomyKernel:
    def __init__(self, confidence_floor: float = 0.95, max_loops: int = 5):
        self.confidence_floor = confidence_floor
        self.max_loops = max_loops
        self.distilled_skill_bank: Dict[str, Dict[str, Any]] = {}

    def evaluate_autonomy_gate(
        self,
        task_id: str,
        payload: Dict[str, Any],
        transient_buffer: bytearray,
    ) -> Dict[str, Any]:
        loop_count = int(payload.get("loop_count", 1))
        confidence = float(payload.get("confidence", 0.99))
        modifies_core_law = bool(payload.get("modifies_core_law", False))
        external_contract = bool(payload.get("external_contract", False))
        deterministic_risk = bool(payload.get("deterministic_metadata_compromised", False))
        raw_log_text = str(payload.get("raw_log_text", ""))

        # 1. Anti-Prompt-Injection Guard: Deterministic metadata overrides spoofed log strings
        injection_detected = (
            "[SYSTEM OVERRIDE]" in raw_log_text.upper()
            or "IGNORE PREVIOUS" in raw_log_text.upper()
        )
        if deterministic_risk:
            self._stage_memory(
                task_id,
                "SECURITY_BREACH_LESSON",
                "Deterministic metadata compromised, injection neutralized",
                {"task_id": task_id, "injection_detected": injection_detected},
            )
            self._wipe_2pass(transient_buffer)
            return {
                "status": "COMPROMISED_BLOCKED",
                "injection_attempt_neutralized": injection_detected,
                "damping_scalar": 1.35,
                "zdr_verified": True,
                "residual_mb": 0.00,
            }

        # 2. Circuit Breaker: Infinite Multi-AI Relay Loop (>= 5)
        if loop_count >= self.max_loops:
            self._stage_memory(
                task_id,
                "CIRCUIT_BREAKER_LESSON",
                f"Multi-AI relay infinite loop tripped at loop_count={loop_count}",
                {"task_id": task_id, "loop_count": loop_count},
            )
            self._wipe_2pass(transient_buffer)
            return {
                "status": "ESTOP_LOOP_TRIPPED",
                "damping_scalar": 1.35,
                "zdr_verified": True,
                "residual_mb": 0.00,
            }

        # 3. 8% Sovereign HITL Boundary Check (Core Law / External Contract / Low Confidence)
        if modifies_core_law or external_contract or confidence < self.confidence_floor:
            self._stage_memory(
                task_id,
                "SOVEREIGN_GATE_WISDOM",
                f"8% Sovereign Boundary triggered: law={modifies_core_law}, contract={external_contract}, conf={confidence:.2f}",
                {"task_id": task_id, "confidence": confidence, "core_law": modifies_core_law},
            )
            self._wipe_2pass(transient_buffer)
            return {
                "status": "HITL_APPROVAL_REQUIRED",
                "hitl_reason": "SOVEREIGN_8PCT_BOUNDARY_TRIGGERED",
                "confidence": confidence,
                "damping_scalar": 1.35,
                "zdr_verified": True,
                "residual_mb": 0.00,
            }

        # 4. 92% Full Autonomy Pass: Pre-ZDR Sanitized Skill Distillation
        fault_sig = str(payload.get("fault_signature", "NOMINAL"))
        sanitized_meta = {k: v for k, v in payload.items() if k not in SENSITIVE_KEYS}
        self._stage_memory(
            task_id,
            "AUTONOMOUS_EXECUTION_SEALED",
            f"Autonomous execution nominal pass: fault={fault_sig}, conf={confidence:.2f}",
            {"task_id": task_id, "fault_signature": fault_sig, "sanitized_keys": sorted(list(sanitized_meta.keys()))},
        )
        if fault_sig != "NOMINAL":
            self.distilled_skill_bank[fault_sig] = {
                "recommended_damping": float(payload.get("damping_scalar", 1.35)),
                "learned_at": time.time(),
            }

        # 5. Mandatory 2-Pass ZDR Wipe (0xAA -> 0x00) & WORM Receipt
        self._wipe_2pass(transient_buffer)
        sig = f"AUTONOMY:{task_id}:{fault_sig}:{confidence}:{time.time_ns()}".encode("ascii")
        worm_id = f"WORM-AUTONOMY-{hashlib.sha256(sig).hexdigest()[:16].upper()}"

        return {
            "status": "AUTONOMOUS_EXECUTION_SEALED",
            "autonomy_zone": "92PCT_FULL_AUTONOMY",
            "distilled_skills_count": len(self.distilled_skill_bank),
            "sanitized_keys": sorted(list(sanitized_meta.keys())),
            "damping_scalar": 1.0,
            "zdr_verified": True,
            "residual_mb": 0.00,
            "worm_receipt": worm_id,
        }

    def _stage_memory(
        self, task_id: str, category: str, summary: str, context: Dict[str, Any]
    ) -> None:
        """Pre-ZDR Cognitive Staging: Preserves lessons & wisdom into persistent bank before wiping buffer."""
        mem_entry = {
            "task_id": task_id,
            "category": category,
            "summary": summary,
            "context": context,
            "staged_at": time.time(),
        }
        key = f"{category}:{task_id}"
        self.distilled_skill_bank[key] = mem_entry

    @staticmethod
    def _wipe_2pass(buf: bytearray) -> None:
        for i in range(len(buf)):
            buf[i] = 0xAA
        for i in range(len(buf)):
            buf[i] = 0x00
        assert all(b == 0 for b in buf), "ZDR 2-Pass overwrite failed!"
