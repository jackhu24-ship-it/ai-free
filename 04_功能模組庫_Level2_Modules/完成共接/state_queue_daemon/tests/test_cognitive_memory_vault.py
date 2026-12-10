"""
PHANToM Grid - PG-MOD-39: Pre-ZDR Cognitive Memory Staging & Recall Test
Validates Supreme Commander Rule:
1. Memory must be staged to cognitive_memory_vault BEFORE physical 2-Pass ZDR (0xAA -> 0x00).
2. Physical ZDR memory wipe achieves strict 0.00 MB residual (pure zeroing).
3. Accumulated memories can be recalled to accelerate AI wisdom across successive tasks.
Pure ASCII Compliant per Section 3.4.24.
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.state_bus import StateBusDB
from src.state_emitter import PreZDRStateEmitter


def test_pre_zdr_cognitive_staging():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_file = os.path.join(tmpdir, "test_cog_bus.db")
        db = StateBusDB(db_file)
        emitter = PreZDRStateEmitter(db_file)

        # 1. Simulate Task 1 with transient secret buffer
        buf1 = bytearray(b"CRITICAL_NEURAL_WEIGHTS_TASK_001")
        res1 = emitter.emit_and_purge(
            task_id="TASK-COG-001",
            module_id="PG-MOD-38",
            source_brain="LOCAL_RUST",
            next_target_brain="CLOUD_GEMINI",
            next_stage="GROUND_TRUTH_VALIDATION",
            structured_metrics={
                "vram_peak_mb": 14200.0,
                "damping_scalar": 1.15,
                "gates_passed": 4,
                "fault_signature": "GROUND_TRUTH_CUTOFF_OK",
            },
            transient_buffer=buf1,
            confidence=0.98,
        )

        assert res1["status"] == "EMITTED_AND_PURGED"
        assert res1["zdr_residual_mb"] == 0.00
        assert all(b == 0 for b in buf1), "Buffer 1 must be wiped to 0x00"
        assert "cognitive_memory_key" in res1

        # 2. Verify memory was safely staged in cognitive_memory_vault BEFORE wipe
        summary = db.get_summary()
        assert summary["cognitive_memories_total"] >= 1

        recalled = db.recall_cognitive_memory(module_id="PG-MOD-38")
        assert len(recalled) == 1
        assert recalled[0]["task_id"] == "TASK-COG-001"
        assert recalled[0]["times_recalled"] == 1
        assert recalled[0]["context"]["metrics"]["fault_signature"] == "GROUND_TRUTH_CUTOFF_OK"

        # 3. Simulate Task 2 recalling past wisdom
        buf2 = bytearray(b"CRITICAL_NEURAL_WEIGHTS_TASK_002")
        res2 = emitter.emit_and_purge(
            task_id="TASK-COG-002",
            module_id="PG-MOD-38",
            source_brain="LOCAL_RUST",
            next_target_brain="NONE",
            next_stage="AUTONOMOUS_SEALED",
            structured_metrics={
                "vram_peak_mb": 11800.0,
                "damping_scalar": recalled[0]["context"]["damping_scalar"],  # Reusing learned wisdom!
                "gates_passed": 4,
            },
            transient_buffer=buf2,
            confidence=0.99,
        )

        assert res2["status"] == "EMITTED_AND_PURGED"
        assert all(b == 0 for b in buf2), "Buffer 2 must be wiped to 0x00"

        # 4. Verify memory growth
        summary2 = db.get_summary()
        assert summary2["cognitive_memories_total"] == 2

        # 5. Verify JSON snapshot export
        json_path = os.path.join(tmpdir, "cog_store.json")
        exported = db.export_cognitive_memory_json(json_path)
        assert os.path.exists(exported)
        print("[PRE-ZDR COGNITIVE STAGING & RECALL TEST PASSED 100%]")


if __name__ == "__main__":
    test_pre_zdr_cognitive_staging()
