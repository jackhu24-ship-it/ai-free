"""
PHANToM Grid - PG-MOD-57-FDE-HYBRID-QNX-NEXUS: Two-Stage Black-Box Sandbox Stress Test
Stage 1 (Scenario A): 20 Consecutive Golden Cycles (QNX 8.0 IPC + Muse Ember 1/3 Cost + Earned Autonomy Level 1->4 Graduation + FDE Evals/AWS CDS + Pre-ZDR Cognitive Recall + ZDR 0.00MB)
Stage 2 (Scenario B): 4 Chaos Sovereign Fault Injections:
  - Chaos 1: QNX User-Space Driver Crash & SecPol Violation -> Isolated Restart without Kernel Panic
  - Chaos 2: Low On-Device Confidence (0.78) -> Firebase Hybrid Cloud Fallback Engaged with 1.35x Damping
  - Chaos 3: Policy Breach in Earned Autonomy -> Immediate Demotion from Level 4 to Level 1 Assisted
  - Chaos 4: Sub-Threshold FDE Eval Score (0.81) -> Deployment Blocked & Diagnostic Two-Way Alert Sent
Pure ASCII Compliant per Section 3.4.24.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.runner import FdeHybridQnxNexusRunner


def run_two_stage_fde_qnx_sandbox_test() -> None:
    runner = FdeHybridQnxNexusRunner(vram_estop_gb=50.0)
    channels = ["RCS", "WHATSAPP", "SMS", "SES"]

    # =========================================================================
    # STAGE 1: 20 Consecutive Golden Cycles (Graduating Trust Level 1 -> Level 4)
    # =========================================================================
    for i in range(20):
        buf = bytearray(f"FDE_QNX_FRAME_{i:02d}".encode("ascii"))
        res = runner.execute_nexus_cycle(
            task_id=f"NEXUS-GOLD-{i:02d}",
            payload={
                "client_name": "ENTERPRISE_FDE_PARTNER",
                "api_key": "sk-fde-qnx-999",
                "customer_phone": "+1-800-555-0100",
                "baseline_tokens": 1500,
                "on_device_confidence": 0.96,
                "fde_eval_score": 0.99,
                "cds_channel": channels[i % 4],
                "fault_signature": "HARNESS_LAYER_DRIFT" if i < 4 else "NOMINAL",
                "damping_scalar": 1.35 if i < 4 else 1.0,
            },
            transient_buffer=buf,
        )
        assert res["status"] == "FDE_HYBRID_QNX_NOMINAL_SEALED"
        assert res["qnx_microkernel"]["ipc_status"] == "QNX_IPC_REPLY_OK"
        assert res["hybrid_ember_router"]["ember_split_tokens"] == 500
        assert res["fde_evals_cds"]["eval_passed"] is True
        assert res["zdr_verified"] is True and res["residual_mb"] == 0.00
        assert "client_name" not in res["sanitized_keys"]
        assert "api_key" not in res["sanitized_keys"]
        assert "customer_phone" not in res["sanitized_keys"]
        assert all(b == 0 for b in buf)

    # Verify Earned Autonomy graduated all the way to LEVEL_4_HANDS_OFF after >=10 passes
    assert res["earned_autonomy"]["autonomy_level"] == "LEVEL_4_HANDS_OFF"
    recalled = runner.recall_cognitive_memory("HARNESS_LAYER_DRIFT")
    assert recalled is not None and recalled["occurrences"] == 4

    # =========================================================================
    # STAGE 2: 4 Chaos Fault & Sovereign Boundary Injections
    # =========================================================================
    # Chaos 1: QNX Driver Crash -> Isolated Restart, Microkernel Healthy
    c1 = runner.execute_nexus_cycle(
        task_id="CHAOS-QNX-01",
        payload={"inject_driver_crash": True},
        transient_buffer=bytearray(b"CHAOS_QNX"),
    )
    assert c1["status"] == "DRIVER_ISOLATED_RESTARTED"
    assert c1["qnx_microkernel"]["microkernel_healthy"] is True

    # Chaos 2: Firebase Hybrid Fallback on Low On-Device Confidence (0.78 < 0.90)
    c2 = runner.execute_nexus_cycle(
        task_id="CHAOS-HYBRID-02",
        payload={"on_device_confidence": 0.78},
        transient_buffer=bytearray(b"CHAOS_HYBRID"),
    )
    assert c2["status"] == "FDE_HYBRID_QNX_NOMINAL_SEALED"
    assert c2["hybrid_ember_router"]["execution_mode"] == "HYBRID_CLOUD_FALLBACK_ENGAGED"
    assert c2["damping_scalar"] == 1.35

    # Chaos 3: Earned Autonomy Policy Breach -> Immediate Demotion from Level 4 to Level 1
    c3 = runner.execute_nexus_cycle(
        task_id="CHAOS-AUTONOMY-03",
        payload={"inject_policy_breach": True},
        transient_buffer=bytearray(b"CHAOS_AUTONOMY"),
    )
    assert c3["status"] == "AUTONOMY_DEMOTED_TO_ASSISTED"
    assert c3["earned_autonomy"]["autonomy_level"] == "LEVEL_1_ASSISTED"

    # Chaos 4: Sub-Threshold FDE Eval Score (0.81 < 0.95) -> Deployment Blocked
    c4 = runner.execute_nexus_cycle(
        task_id="CHAOS-EVAL-04",
        payload={"fde_eval_score": 0.81},
        transient_buffer=bytearray(b"CHAOS_EVAL"),
    )
    assert c4["status"] == "FDE_EVAL_BELOW_THRESHOLD_BLOCKED"

    print("[ FDE HYBRID QNX NEXUS STAGE 1 (20 GOLDEN CYCLES) & STAGE 2 (4 SOVEREIGN CHAOS GATES) 100% PASS ]")


if __name__ == "__main__":
    run_two_stage_fde_qnx_sandbox_test()
