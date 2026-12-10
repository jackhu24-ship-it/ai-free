"""
PHANToM Grid - PG-MOD-57-FDE-HYBRID-QNX-NEXUS
Step 3: Four Sovereign Hard-Gate Atomic Closure Verification Suite.
Pure ASCII Compliant per Section 3.4.24.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.runner import FdeHybridQnxNexusRunner


def test_four_sovereign_gates_closure() -> None:
    runner = FdeHybridQnxNexusRunner(vram_estop_gb=50.0)

    # Gate 1: Nominal 4-Pillar Pass (QNX IPC + Muse Ember 1/3 Cost + Earned Autonomy + FDE Evals/CDS + ZDR 0.00MB)
    b1 = bytearray(b"NOMINAL_MOD57_BUFFER")
    r1 = runner.execute_nexus_cycle(
        task_id="CLOSURE-NOMINAL-01",
        payload={
            "client_name": "CONFIDENTIAL_QNX_OEM",
            "customer_phone": "+1-555-0199",
            "baseline_tokens": 1200,
            "on_device_confidence": 0.98,
            "fde_eval_score": 0.99,
            "cds_channel": "RCS",
            "fault_signature": "QNX_CAN_JITTER_RESOLVED",
            "damping_scalar": 1.35,
        },
        transient_buffer=b1,
    )
    assert r1["status"] == "FDE_HYBRID_QNX_NOMINAL_SEALED"
    assert r1["qnx_microkernel"]["ipc_status"] == "QNX_IPC_REPLY_OK"
    assert r1["hybrid_ember_router"]["ember_split_tokens"] == 400
    assert r1["hybrid_ember_router"]["execution_mode"] == "ON_DEVICE_EDGE_PRIMARY"
    assert r1["fde_evals_cds"]["eval_passed"] is True
    assert r1["fde_evals_cds"]["aws_cds_dispatch"]["channel"] == "RCS"
    assert r1["residual_mb"] == 0.00
    assert all(b == 0 for b in b1)
    assert "client_name" not in r1["sanitized_keys"]
    assert "customer_phone" not in r1["sanitized_keys"]
    recalled = runner.recall_cognitive_memory("QNX_CAN_JITTER_RESOLVED")
    assert recalled is not None and recalled["recommended_damping"] == 1.35

    # Gate 2: QNX 8.0 SecPol Capability Denial & Isolated Driver Restart
    b2 = bytearray(b"QNX_SECPOL_BUFFER")
    r2 = runner.execute_nexus_cycle(
        task_id="CLOSURE-QNX-02",
        payload={"inject_secpol_violation": True},
        transient_buffer=b2,
    )
    assert r2["status"] == "SECPOL_CAPABILITY_DENIED"
    assert r2["qnx_microkernel"]["microkernel_healthy"] is True
    assert r2["damping_scalar"] == 1.35
    assert all(b == 0 for b in b2)

    # Gate 3: Earned Autonomy Demotion & CodeTinder Left-Swipe Rejection
    b3 = bytearray(b"CODETINDER_BUFFER")
    r3 = runner.execute_nexus_cycle(
        task_id="CLOSURE-SWIPE-03",
        payload={"trigger_codetinder_swipe": True, "codetinder_swipe": "SWIPE_LEFT_REJECT"},
        transient_buffer=b3,
    )
    assert r3["status"] == "CODETINDER_SWIPE_REJECTED"
    assert r3["damping_scalar"] == 1.35
    assert all(b == 0 for b in b3)

    # Gate 4: 50GB VRAM E-STOP + 100% Pure ASCII Check across all Spec, Diagram, and Config files
    b4 = bytearray(b"VRAM_ESTOP_BUFFER")
    r4 = runner.execute_nexus_cycle(
        task_id="CLOSURE-VRAM-04",
        payload={"vram_used_gb": 50.8},
        transient_buffer=b4,
    )
    assert r4["status"] == "ESTOP_VRAM_50GB_TRIPPED"
    assert all(b == 0 for b in b4)

    root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    for rel in (
        "README.md",
        "config/task_spec.yaml",
        "docs/SPEC_57_FDE_HYBRID_QNX_NEXUS.md",
        "docs/TABLE_01_DEFENSE_MATRIX.md",
        "diagrams/01_fde_qnx_topology.mmd",
        "diagrams/02_qnx_ipc_seq.mmd",
        "diagrams/03_earned_autonomy_fsm.mmd",
        "diagrams/04_ember_fde_cds_safety.mmd",
    ):
        with open(os.path.join(root, rel), "r", encoding="utf-8") as fh:
            assert fh.read().isascii(), f"Non-ASCII detected in {rel}"

    print("[ PG-MOD-57 STEP 3 FOUR SOVEREIGN GATES ATOMIC CLOSURE 100% PASS - ZDR 0.00MB ]")


if __name__ == "__main__":
    test_four_sovereign_gates_closure()
