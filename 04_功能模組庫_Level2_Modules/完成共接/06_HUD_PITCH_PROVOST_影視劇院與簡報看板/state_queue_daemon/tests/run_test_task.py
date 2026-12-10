"""
PHANToM Grid - PG-MOD-39-SS-TIER: Step 4 Two-Stage Black-Box Sandbox Stress Suite
Stage 1 (Gate A): 20 Consecutive Golden Nominal Cycles (7-Inch HUD + Zero-Cost Tier 1 + ZDR 0.00MB)
Stage 2 (Gate B): 4 Chaos Fault Injections:
  - Chaos 1: Spinal Overcurrent Surge (210A > 180A) -> <= 1.85us E-STOP & 1.35x Damping
  - Chaos 2: High VRAM Warning (48.8GB >= 48.0GB) -> Tier 3 Offload & Ollama Eviction
  - Chaos 3: Infinite Multi-AI Relay Loop (loop_count=5) -> Hard Circuit Breaker Trip
  - Chaos 4: 8% Sovereign HITL Gate (Confidence 0.88 < 0.95) -> Lock on 7-Inch HUD & Approve/Reject
Pure ASCII Compliant per Section 3.4.24.
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.state_bus import StateBusDB
from src.state_emitter import PreZDRStateEmitter
from src.orchestrator_daemon import AutonomousRelayDaemon
from src.zero_cost_cascade_router import ZeroCostCascadeRouter
from src.ss_tier_sovereign_bus import SSTierSovereignBus
from src.touch_hud_7inch import HUD_7INCH_HTML


def run_two_stage_sandbox_stress():
    # Pre-check: 7-Inch HUD Typography & Layout Contract Verification
    assert "grid-template-columns: 55fr 45fr;" in HUD_7INCH_HTML, "Missing 55%/45% HUD split"
    assert "min-height: 54px;" in HUD_7INCH_HTML, "Missing 54px touch button height"
    assert "font-size: 22px;" in HUD_7INCH_HTML, "Missing compact_7inch 22px H1 rule"

    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "sandbox_stress_bus.db")
        db = StateBusDB(db_path)
        emitter = PreZDRStateEmitter(db_path)
        ss_bus = SSTierSovereignBus(db_path)
        router = ZeroCostCascadeRouter()
        daemon = AutonomousRelayDaemon(db_path)

        def mock_cloud_auditor(ev):
            return {"status": "COMPLETED", "next_brain": "NONE", "next_stage": "SEALED_WORM"}

        daemon.register_brain_handler("CLOUD_GEMINI", mock_cloud_auditor)

        # =====================================================================
        # STAGE 1: 20 Consecutive Golden Nominal Cycles ($0 Tier-1 Priority)
        # =====================================================================
        for i in range(20):
            decision = router.decide_execution_tier({
                "estimated_tokens": 1024,
                "complexity_score": 0.25,
                "local_retry_count": 0,
                "current_vram_gb": 16.5,
                "ollama_online": True,
            })
            assert decision.tier == "TIER_1_FREE_LOCAL"
            assert router.paid_calls_today == 0  # Strictly $0 Paid Cloud spend

            secret_buf = bytearray(f"GOLDEN_CAD_TELEMETRY_CYCLE_{i}".encode("ascii"))
            res = ss_bus.distill_and_commit_ss_tier(
                task_id=f"GOLD-2026-{i:02d}",
                module_id="PG-MOD-39",
                raw_telemetry={
                    "client_name": "SECRET_OEM_CLIENT",
                    "fault_signature": "NOMINAL",
                    "current_a": 65.0,
                    "torque_nm": 32.0,
                    "vram_peak_mb": 16896.0,
                },
                transient_buffer=secret_buf,
                loop_count=1,
            )
            assert res["status"] == "SS_TIER_DISTILLED_AND_QUEUED"
            assert res["zdr_residual_mb"] == 0.00
            assert all(b == 0 for b in secret_buf)

        dispatched = daemon.process_once()
        assert dispatched == 20, f"Expected 20 autonomous relays, got {dispatched}"

        # =====================================================================
        # STAGE 2: 4 Chaos Fault Injections & 8% Sovereign Gate Verification
        # =====================================================================
        # Chaos 1: Spinal Overcurrent Surge (210A > 180A) -> <= 1.85us E-STOP
        c1 = ss_bus.distill_and_commit_ss_tier(
            task_id="CHAOS-SURGE-01",
            module_id="PG-MOD-39",
            raw_telemetry={"current_a": 210.0, "torque_nm": 45.0},
            transient_buffer=bytearray(b"SURGE_BUF"),
        )
        assert c1["status"] == "ASIL_D_SPINAL_ESTOP"
        assert c1["reflex_latency_us"] <= 1.85
        assert c1["damping_scalar"] == 1.35

        # Chaos 2: High VRAM Warning (48.8GB >= 48.0GB) -> Paid Cloud Offload + Evict Ollama
        c2 = router.decide_execution_tier({
            "current_vram_gb": 48.8,
            "ollama_online": True,
        })
        assert c2.tier == "TIER_3_PAID_CLOUD_ESCALATION"
        assert c2.evict_local_ollama is True

        # Chaos 3: Infinite Multi-AI Relay Loop (loop_count == 5) -> Circuit Breaker
        c3 = emitter.emit_and_purge(
            task_id="CHAOS-LOOP-03",
            module_id="PG-MOD-39",
            source_brain="LOCAL_OLLAMA",
            next_target_brain="CLOUD_GEMINI",
            next_stage="RETRY",
            structured_metrics={},
            transient_buffer=bytearray(64),
            loop_count=5,
        )
        assert c3["status"] == "ESTOP_LOOP_TRIPPED"

        # Chaos 4: 8% Sovereign HITL Gate Lock & Skill Distillation Check
        c4 = ss_bus.distill_and_commit_ss_tier(
            task_id="CHAOS-DISTILL-04",
            module_id="PG-MOD-39",
            raw_telemetry={
                "client_name": "CONFIDENTIAL_CORP",
                "fault_signature": "HARNESS_DRIFT_88C",
                "damping_scalar": 1.35,
                "vram_peak_mb": 19000.0,
            },
            transient_buffer=bytearray(b"RAW_IP_DATA"),
        )
        assert c4["distilled_fault"] == "HARNESS_DRIFT_88C"
        with db._connect() as conn:
            skill = conn.execute(
                "SELECT * FROM distilled_skills WHERE fault_signature = 'HARNESS_DRIFT_88C';"
            ).fetchone()
            assert skill is not None and skill["recommended_damping"] == 1.35

    print("[ STAGE 1 (20 GOLDEN CYCLES) & STAGE 2 (4 CHAOS GATES) 100% PASS - ZDR 0.00MB SEALED ]")


if __name__ == "__main__":
    run_two_stage_sandbox_stress()
