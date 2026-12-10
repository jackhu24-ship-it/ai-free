"""
PHANToM Grid - PG-MOD-39: Step 3 Atomic Closure Verification
Validates:
Gate 1: Pre-ZDR Structured Emission + WORM Receipt
Gate 2: Strict 0.00MB Transient Buffer Wipe (0xAA -> 0x00)
Gate 3: Zero-Human Multi-AI Relay Dispatch (LOCAL_RUST -> CLOUD_GEMINI -> COMPLETED)
Gate 4: Infinite Loop Circuit Breaker (loop_count >= 5 -> ESTOP)
Pure ASCII Compliant per Section 3.4.24.
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.state_emitter import PreZDRStateEmitter
from src.orchestrator_daemon import AutonomousRelayDaemon


def run_closure_tests():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_file = os.path.join(tmpdir, "test_state_bus.db")
        emitter = PreZDRStateEmitter(db_file)
        daemon = AutonomousRelayDaemon(db_file)

        relay_trace = []

        def mock_cloud_gemini_reviewer(event_row):
            relay_trace.append(("CLOUD_GEMINI", event_row["task_id"], event_row["current_stage"]))
            return {"status": "COMPLETED", "next_brain": "NONE", "next_stage": "SEALED"}

        daemon.register_brain_handler("CLOUD_GEMINI", mock_cloud_gemini_reviewer)

        # Gate 1 & 2: Emit structured metrics and wipe transient buffer
        secret_buf = bytearray(b"SENSITIVE_CAD_AND_VRAM_PAYLOAD_9912")
        res = emitter.emit_and_purge(
            task_id="TASK-2026-001",
            module_id="PG-MOD-38",
            source_brain="LOCAL_RUST",
            next_target_brain="CLOUD_GEMINI",
            next_stage="SECOND_OPINION_AUDIT",
            structured_metrics={"vram_peak_mb": 18420.5, "damping_scalar": 1.0, "gates_passed": 4},
            transient_buffer=secret_buf,
            loop_count=1,
        )
        assert res["status"] == "EMITTED_AND_PURGED"
        assert res["zdr_residual_mb"] == 0.00
        assert res["worm_receipt"].startswith("WORM-BUS-")
        assert all(b == 0 for b in secret_buf)

        # Gate 3: Daemon automatically dispatches to CLOUD_GEMINI without human prompt
        dispatched = daemon.process_once()
        assert dispatched == 1
        assert len(relay_trace) == 1
        assert relay_trace[0] == ("CLOUD_GEMINI", "TASK-2026-001", "SECOND_OPINION_AUDIT")

        # Gate 4: Infinite loop protection (>= 5)
        trip_res = emitter.emit_and_purge(
            task_id="TASK-2026-LOOP",
            module_id="PG-MOD-38",
            source_brain="LOCAL_OLLAMA",
            next_target_brain="CLOUD_GEMINI",
            next_stage="RETRY",
            structured_metrics={},
            transient_buffer=bytearray(64),
            loop_count=5,
        )
        assert trip_res["status"] == "ESTOP_LOOP_TRIPPED"

        print("[ALL 4 HARD GATES PASSED - PG-MOD-39 STATE BUS & RELAY DAEMON SEALED]")


if __name__ == "__main__":
    run_closure_tests()
