"""
PHANToM Grid - Lv.3 Full Autonomous Cross-Brain Closure Verification
Zero-Mock Real Headless Google Gemini HTTPS API Test:
  Local Sandbox Test -> C: state_bus.db (Pre-ZDR 0.00MB) -> AutonomousRelayDaemon
  -> Real Google Gemini REST API Second-Opinion Audit -> Auto-Sync SSOT handoff.md
Pure ASCII Compliant per Section 3.4.24.
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.cloud_gemini_bridge import CloudGeminiBridge
from src.orchestrator_daemon import AutonomousRelayDaemon
from src.state_emitter import PreZDRStateEmitter


def run_lv3_live_gemini_closure() -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "lv3_state_bus.db")
        handoff_mock_ssot = os.path.join(tmpdir, "handoff_ssot_preview.md")
        with open(handoff_mock_ssot, "w", encoding="utf-8") as fh:
            fh.write("# SSOT Handoff Preview\n")

        emitter = PreZDRStateEmitter(db_path)
        bridge = CloudGeminiBridge(handoff_path=handoff_mock_ssot, use_live_api=True)
        daemon = AutonomousRelayDaemon(db_path)

        cloud_results = []

        def tracked_cloud_handler(ev):
            res = bridge.review_event(ev)
            cloud_results.append(res)
            return res

        daemon.register_brain_handler("CLOUD_GEMINI", tracked_cloud_handler)

        # Step 1: Local sandbox emits sanitized test proof & wipes RAM (0xAA -> 0x00)
        buf = bytearray(b"LV3_LOCAL_RUST_TELEMETRY_BUFFER")
        emit_res = emitter.emit_and_purge(
            task_id="LV3-CROSS-BRAIN-001",
            module_id="PG-MOD-39",
            source_brain="LOCAL_RUST",
            next_target_brain="CLOUD_GEMINI",
            next_stage="SECOND_OPINION_CLOUD_AUDIT",
            structured_metrics={
                "gates_passed": 4,
                "vram_peak_mb": 18240.0,
                "damping_scalar": 1.0,
                "zdr_residual_mb": 0.0,
                "critical_faults": 0,
            },
            transient_buffer=buf,
            loop_count=1,
        )
        assert emit_res["status"] == "EMITTED_AND_PURGED"
        assert all(b == 0 for b in buf)

        # Step 2: Daemon wakes up & calls REAL Google Gemini HTTPS API without human touch
        dispatched = daemon.process_once()
        assert dispatched == 1
        assert len(cloud_results) == 1
        verdict = cloud_results[0]
        print("LV3_CLOUD_RESULT:", json.dumps(verdict, ensure_ascii=True))

        assert verdict["api_mode"].startswith("LIVE_GEMINI_HTTPS("), f"Unexpected mode: {verdict}"
        assert verdict["status"] == "COMPLETED"
        assert verdict["confidence"] >= 0.95
        assert verdict["handoff_synced"] is True

        with open(handoff_mock_ssot, "r", encoding="utf-8") as fh:
            ssot_text = fh.read()
        assert "[LV3-AUTO-SEAL]" in ssot_text and "LV3-CROSS-BRAIN-001" in ssot_text
        print("[ LV.3 FULL AUTONOMOUS CROSS-BRAIN CLOSURE (REAL GEMINI HTTPS -> SSOT) 100% PASS ]")


if __name__ == "__main__":
    run_lv3_live_gemini_closure()
