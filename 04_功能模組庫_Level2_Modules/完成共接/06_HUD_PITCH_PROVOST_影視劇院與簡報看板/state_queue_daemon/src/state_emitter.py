"""
PHANToM Grid - PG-MOD-39: Pre-ZDR Structured State Emitter
Persists sanitized structured execution metrics into SQLite state bus
immediately before executing 2-Pass ZDR physical memory purge (0xAA -> 0x00).
Pure ASCII Compliant per Section 3.4.24.
"""
import hashlib
import json
import time
from typing import Any, Dict, Optional

from .state_bus import StateBusDB


PII_FORBIDDEN_KEYS = {
    "client_name",
    "customer_name",
    "email",
    "ip_address",
    "file_path",
    "secret_token",
    "api_key",
}


def sanitize_metrics(raw: Dict[str, Any]) -> Dict[str, Any]:
    """Strip PII fields prior to database persistence or skill distillation."""
    return {k: v for k, v in raw.items() if k.lower() not in PII_FORBIDDEN_KEYS}


def execute_two_pass_zdr(buf: Optional[bytearray]) -> float:
    """Execute 2-Pass physical memory wipe (0xAA -> 0x00) and verify 0.00 MB residual."""
    if buf is None or len(buf) == 0:
        return 0.00
    for i in range(len(buf)):
        buf[i] = 0xAA
    for i in range(len(buf)):
        buf[i] = 0x00
    assert all(b == 0 for b in buf), "ZDR 2-Pass overwrite verification failed"
    return 0.00


def generate_worm_receipt(prefix: str, payload: Dict[str, Any]) -> str:
    """Generate deterministic SHA-256 WORM audit receipt."""
    digest = hashlib.sha256(
        json.dumps(payload, sort_keys=True, default=str).encode("ascii", "ignore")
    ).hexdigest()[:16].upper()
    return f"WORM-{prefix}-{digest}"


class PreZDRStateEmitter:
    def __init__(self, db_path: str = "state_bus.db") -> None:
        self.db = StateBusDB(db_path)

    def emit_and_purge(
        self,
        task_id: str,
        module_id: str,
        source_brain: str,
        next_target_brain: str,
        next_stage: str,
        structured_metrics: Dict[str, Any],
        transient_buffer: Optional[bytearray] = None,
        loop_count: int = 1,
        confidence: float = 0.99,
    ) -> Dict[str, Any]:
        # 1. Hard Gate: Loop Runaway Circuit Breaker (>= 5)
        if loop_count >= 5:
            # Pre-ZDR Staging: Move failure lesson to cognitive vault before memory purge
            self.db.stage_cognitive_memory(
                task_id=task_id,
                module_id=module_id,
                category="CIRCUIT_BREAKER_LESSON",
                summary=f"Runaway loop detected in {module_id} (loop_count={loop_count})",
                context={"task_id": task_id, "loop_count": loop_count, "reason": "CIRCUIT_BREAKER_HITL"},
                score=0.1,
            )
            self.db.upsert_task(
                task_id=task_id,
                module_id=module_id,
                current_stage="CIRCUIT_BREAKER_HITL",
                target_brain="HUMAN_COMMANDER",
                status="ESTOP_LOOP_TRIPPED",
                loop_count=loop_count,
            )
            self._wipe_buffer_2pass(transient_buffer)
            return {"status": "ESTOP_LOOP_TRIPPED", "zdr_residual_mb": 0.00}

        # 2. Persist sanitized structured result before memory wipe
        now = time.time()
        sanitized = sanitize_metrics(structured_metrics)
        sanitized.setdefault("confidence", float(confidence))
        vram_peak = float(sanitized.get("vram_peak_mb", 0.0))
        damping = float(sanitized.get("damping_scalar", 1.0))
        payload_str = json.dumps(sanitized, ensure_ascii=True, sort_keys=True)

        # 3. Advance task state to trigger background daemon automatically
        self.db.upsert_task(
            task_id=task_id,
            module_id=module_id,
            current_stage=next_stage,
            target_brain=next_target_brain,
            status="READY_FOR_RELAY",
            loop_count=loop_count,
        )

        with self.db._connect() as conn:
            conn.execute(
                """
                INSERT INTO state_snapshots (task_id, source_brain, payload_json, vram_peak_mb, damping_scalar, created_at)
                VALUES (?, ?, ?, ?, ?, ?);
                """,
                (task_id, source_brain, payload_str, vram_peak, damping, now),
            )

        # 3.5. Pre-ZDR Cognitive Memory Staging: Move memory to vault BEFORE physical wipe
        cat = "FAULT_MITIGATION" if "fault_signature" in sanitized and sanitized["fault_signature"] != "NOMINAL" else "AUTONOMOUS_INSIGHT"
        summary_text = f"Execution insight for {module_id} at {next_stage} (Conf {confidence:.2f})"
        if "fault_signature" in sanitized:
            summary_text += f" [Fault: {sanitized['fault_signature']}]"

        cog_mem_key = self.db.stage_cognitive_memory(
            task_id=task_id,
            module_id=module_id,
            category=cat,
            summary=summary_text,
            context={
                "task_id": task_id,
                "module_id": module_id,
                "stage": next_stage,
                "target_brain": next_target_brain,
                "confidence": confidence,
                "vram_peak_mb": vram_peak,
                "damping_scalar": damping,
                "metrics": sanitized,
            },
            score=confidence,
        )

        # 4. Execute mandatory 2-Pass ZDR Physical Overwrite (0xAA -> 0x00)
        self._wipe_buffer_2pass(transient_buffer)

        # 5. Issue immutable SHA-256 WORM receipt
        raw_sig = f"{task_id}:{module_id}:{next_stage}:{payload_str}:{now}".encode("ascii")
        full_hash = hashlib.sha256(raw_sig).hexdigest()
        receipt_id = f"WORM-BUS-{full_hash[:16].upper()}"

        with self.db._connect() as conn:
            conn.execute(
                """
                INSERT INTO worm_receipts (receipt_id, task_id, zdr_residual_mb, sha256_hash, sealed_at)
                VALUES (?, ?, ?, ?, ?);
                """,
                (receipt_id, task_id, 0.00, full_hash, now),
            )

        return {
            "status": "EMITTED_AND_PURGED",
            "task_id": task_id,
            "next_stage": next_stage,
            "next_target_brain": next_target_brain,
            "zdr_residual_mb": 0.00,
            "worm_receipt": receipt_id,
            "cognitive_memory_key": cog_mem_key,
        }

    @staticmethod
    def _wipe_buffer_2pass(buf: Optional[bytearray]) -> None:
        if buf is None:
            return
        for i in range(len(buf)):
            buf[i] = 0xAA
        for i in range(len(buf)):
            buf[i] = 0x00
        assert all(b == 0 for b in buf), "ZDR 2-Pass overwrite verification failed"
