"""
PHANToM Grid - PG-MOD-61-AGENT-FULLSTACK-NEXUS: Step 3 & Step 4 Black-Box Stress Suite
Validates:
1. Scenario A: 20 Consecutive Golden Runs with Sticky Local Session Lock + True In-Place Buffer 2-Pass ZDR
2. Scenario B: Chaos Fault Injections (Loop Runaway >=5, 50GB VRAM, MCP Over-Torque >85Nm, 210A Surge, Edge Physics-LoRA Drift)
3. Commander Xiaomi Rule 202 Upgrade Verification:
   - Confidentiality Override over Sticky Cloud Lock (CLOUD_SYSTEM2 lock overridden when contains_confidential_data=True)
   - Full-Stack LangGraph + MCP 1-to-1 Host Isolation + Pre-ZDR Cognitive Memory Recall
Pure ASCII Compliant per Section 3.4.24.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.runner import AgentFullstackRunner


def run_verification() -> None:
    runner = AgentFullstackRunner()

    # =========================================================================
    # Scenario A: 20 Consecutive Golden Runs with Sticky Local Session Lock
    # =========================================================================
    for i in range(20):
        caller_buf = bytearray(f"SENSITIVE_HARNESS_FRAME_{i:02d}".encode("ascii"))
        res = runner.execute_cycle(
            {
                "client_name": "TGB_CONFIDENTIAL",
                "api_key": "sk-secret-61",
                "estimated_tokens": 1024 if i == 0 else 8000,
                "complexity_score": 0.2 if i == 0 else 0.9,
                "current_vram_gb": 22.5,
                "target_torque_nm": 45.0,
                "measured_current_a": 70.0,
                "actual_torque_nm": 46.2,
                "lock_session": True,
                "fault_signature": "STICKY_SESSION_VERIFIED" if i == 0 else "NOMINAL",
            },
            transient_buffer=caller_buf,
        )
        assert res["status"] == "COMPUTE_NOMINAL"
        assert res["target_brain"] == "LOCAL_OLLAMA"  # Sticky lock prevents Cloud drift on step 2+
        assert res["damping_scalar"] == 1.0
        assert res["zdr_verified"] is True
        assert res["residual_mb"] == 0.00
        assert "client_name" not in res["sanitized_keys"]
        assert "api_key" not in res["sanitized_keys"]
        assert all(b == 0 for b in caller_buf)  # True in-place caller buffer zeroed!

    runner.router.release_session_lock()

    # =========================================================================
    # Commander Xiaomi Rule 202 Upgrade Check: Confidentiality Overrides Cloud Sticky Lock
    # =========================================================================
    d_cloud = runner.router.route_task(
        estimated_tokens=9000,
        complexity_score=0.95,
        current_vram_gb=20.0,
        contains_confidential_data=False,
        lock_session=True,
    )
    assert d_cloud.target_brain == "CLOUD_SYSTEM2"

    # Next step has confidential data -> MUST override sticky CLOUD_SYSTEM2 back to LOCAL_OLLAMA!
    d_override = runner.router.route_task(
        estimated_tokens=9000,
        complexity_score=0.95,
        current_vram_gb=20.0,
        contains_confidential_data=True,
        lock_session=True,
    )
    assert d_override.target_brain == "LOCAL_OLLAMA"
    assert d_override.reason == "CONFIDENTIAL_DATA_OVERRIDES_CLOUD_STICKY_LOCK"
    runner.router.release_session_lock()

    # =========================================================================
    # Scenario B: Chaos Fault Injections
    # =========================================================================
    # Chaos 1: Infinite Reasoning Loop (>= 5)
    c1 = runner.execute_cycle({"loop_count": 5})
    assert c1["status"] == "LOOP_CIRCUIT_BREAKER_TRIPPED" and c1["damping_scalar"] == 1.35

    # Chaos 2: 50GB VRAM Ceiling Breach
    c2 = runner.execute_cycle({"current_vram_gb": 50.2})
    assert c2["status"] == "VRAM_MELTDOWN_ESTOP" and c2["estop_active"] is True

    # Chaos 3: MCP Boundary Violation (> 85Nm)
    c3 = runner.execute_cycle({"target_torque_nm": 92.0})
    assert c3["status"] == "MCP_HARD_GATE_VIOLATION"

    # Chaos 4: Spinal Overcurrent Surge (210A > 180A) + Edge Physics-LoRA Drift
    c4 = runner.execute_cycle({"measured_current_a": 210.0})
    assert c4["status"] == "SPINAL_REFLEX_ESTOP" and c4["reflex_latency_us"] <= 1.85

    c5 = runner.execute_cycle({"target_torque_nm": 40.0, "actual_torque_nm": 48.0})
    assert c5["lora_healed"] is True and c5["damping_scalar"] == 1.35 and c5["post_heal_loss"] < 0.05

    print("[ ALL 4 HARD GATES & SCENARIO A/B STRESS TESTS 100% PASS - ZDR 0.00MB SEALED ]")


if __name__ == "__main__":
    run_verification()
