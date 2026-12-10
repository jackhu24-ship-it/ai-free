"""
PHANToM Grid - PG-MOD-59-INDUSTRIAL-AGENT-CAD-HAL-NEXUS
Step 3: Four Sovereign Hard-Gate Atomic Closure Verification Suite.
Pure ASCII Compliant per Section 3.4.24.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.runner import IndustrialAgentCadHalRunner


def test_four_sovereign_gates_closure() -> None:
    runner = IndustrialAgentCadHalRunner(vram_estop_gb=50.0)

    # Gate 1: Nominal Pass (Tri-Framework + MCP 2026 HAL <=85Nm + AutoCAD 9-Layer CC=1 + ZDR 0.00MB)
    b1 = bytearray(b"NOMINAL_MOD59_BUFFER")
    r1 = runner.execute_industrial_cycle(
        task_id="CLOSURE-NOMINAL-01",
        payload={
            "client_name": "TGB_911976_HARNESS_PLANT",
            "proprietary_dwg_password": "dwg-secret-key",
            "requested_torque_nm": 55.0,
            "fault_signature": "L9_MODEL_DIGIT_ISOLATED",
            "damping_scalar": 1.35,
        },
        transient_buffer=b1,
    )
    assert r1["status"] == "INDUSTRIAL_AGENT_CAD_HAL_SEALED"
    assert r1["tri_framework"]["crewai_contract_valid"] is True
    assert r1["mcp_industrial_hal"]["clamped_torque_nm"] == 55.0
    assert r1["autocad_9layer"]["total_layers"] == 9
    assert r1["autocad_9layer"]["l2_connected_components"] == 1
    assert r1["autocad_9layer"]["l3_pin_digit_collisions"] == 0
    assert r1["residual_mb"] == 0.00
    assert all(b == 0 for b in b1)
    assert "client_name" not in r1["sanitized_keys"]
    assert "proprietary_dwg_password" not in r1["sanitized_keys"]
    recalled = runner.recall_cognitive_memory("L9_MODEL_DIGIT_ISOLATED")
    assert recalled is not None and recalled["recommended_damping"] == 1.35

    # Gate 2: MCP 2026 Deprecated Primitive Rejection (-32001) & Torque Envelope Clamp (130Nm -> 85Nm)
    b2 = bytearray(b"MCP_HAL_BUFFER")
    r2_dep = runner.execute_industrial_cycle(
        task_id="CLOSURE-MCP-02A",
        payload={"mcp_method": "sampling/createMessage"},
        transient_buffer=b2,
    )
    assert r2_dep["status"] == "MCP_DEPRECATED_OR_STATEFUL_REJECTED"
    assert r2_dep["mcp_industrial_hal"]["jsonrpc_error_code"] == -32001
    assert all(b == 0 for b in b2)

    b2_clamp = bytearray(b"TORQUE_CLAMP_BUFFER")
    r2_clamp = runner.execute_industrial_cycle(
        task_id="CLOSURE-TORQUE-02B",
        payload={"requested_torque_nm": 130.0},
        transient_buffer=b2_clamp,
    )
    assert r2_clamp["status"] == "INDUSTRIAL_AGENT_CAD_HAL_SEALED"
    assert r2_clamp["mcp_industrial_hal"]["clamped_torque_nm"] == 85.0
    assert r2_clamp["damping_scalar"] == 1.35
    assert all(b == 0 for b in b2_clamp)

    # Gate 3: AutoCAD Rule 117 Inline Series Fuse JEF-709J Continuity Guard
    b3 = bytearray(b"CAD_FUSE_BUFFER")
    r3 = runner.execute_industrial_cycle(
        task_id="CLOSURE-CAD-03",
        payload={"remove_series_fuse_from_l2": True},
        transient_buffer=b3,
    )
    assert r3["status"] == "L2_DISCONNECTED_FUSE_MISSING"
    assert r3["autocad_9layer"]["l2_connected_components"] == 3
    assert r3["damping_scalar"] == 1.35
    assert all(b == 0 for b in b3)

    # Gate 4: 50GB VRAM E-STOP + 100% Pure ASCII Check across all Spec, Diagram, and Config files
    b4 = bytearray(b"VRAM_ESTOP_BUFFER")
    r4 = runner.execute_industrial_cycle(
        task_id="CLOSURE-VRAM-04",
        payload={"vram_used_gb": 52.0},
        transient_buffer=b4,
    )
    assert r4["status"] == "ESTOP_VRAM_50GB_TRIPPED"
    assert all(b == 0 for b in b4)

    root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    for rel in (
        "README.md",
        "config/task_spec.yaml",
        "docs/SPEC_59_INDUSTRIAL_AGENT_CAD_HAL_NEXUS.md",
        "docs/TABLE_01_DEFENSE_MATRIX.md",
        "diagrams/01_industrial_cad_hal_topology.mmd",
        "diagrams/02_tri_framework_mcp_seq.mmd",
        "diagrams/03_autocad_9layer_fsm.mmd",
        "diagrams/04_mcp_hal_torque_clamp.mmd",
    ):
        with open(os.path.join(root, rel), "r", encoding="utf-8") as fh:
            assert fh.read().isascii(), f"Non-ASCII detected in {rel}"

    print("[ PG-MOD-59 STEP 3 FOUR SOVEREIGN GATES ATOMIC CLOSURE 100% PASS - ZDR 0.00MB ]")


if __name__ == "__main__":
    test_four_sovereign_gates_closure()
