"""
PHANToM Grid - PG-MOD-60-HIL-TRIBRAIN-MCP-V2
Step 3: Four Sovereign Hard-Gate Atomic Closure Verification Suite.
Pure ASCII Compliant per Section 3.4.24.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.runner import HilTriBrainMcpV2Runner


def test_four_sovereign_gates_closure() -> None:
    runner = HilTriBrainMcpV2Runner(vram_estop_gb=50.0)

    # Gate 1: Nominal 3-Timescale Tri-Brain + Stateless SHM MCP 2.0 + Shadow SIL Convergence + ZDR 0.00MB
    b1 = bytearray(b"NOMINAL_MOD60_BUFFER")
    r1 = runner.execute_hil_cycle(
        task_id="CLOSURE-NOMINAL-01",
        payload={
            "client_name": "CONFIDENTIAL_ROBOTICS_FAB",
            "proprietary_process_recipe": "SECRET_WELD_CURVE_99",
            "raw_vehicle_vin": "VIN-SECRET-2026",
            "fieldbus_protocol": "ETHERCAT",
            "move_to_waypoint": {"x": 5.0, "y": 3.0, "max_vel": 8.0},
            "requested_torque_nm": 45.0,
            "fault_signature": "ETHERCAT_JITTER_COMPENSATED",
            "damping_scalar": 1.35,
        },
        transient_buffer=b1,
    )
    assert r1["status"] == "HIL_TRIBRAIN_MCP_V2_SEALED"
    assert r1["shadow_sil_time_travel"]["graph_status"] == "SHADOW_SIL_AND_HIL_CONVERGED"
    assert r1["stateless_shm_mcp_v2"]["transport"] == "ZERO_COPY_SHM_STATELESS_META"
    assert r1["tri_timescale_brain"]["fast_1000hz_rust_reflex"]["fieldbus"] == "ETHERCAT"
    assert r1["tri_timescale_brain"]["mid_50hz_physics_lora"]["sram_used_mb"] <= 2.0
    assert r1["residual_mb"] == 0.00
    assert all(b == 0 for b in b1)
    assert "client_name" not in r1["sanitized_keys"]
    assert "proprietary_process_recipe" not in r1["sanitized_keys"]
    assert "raw_vehicle_vin" not in r1["sanitized_keys"]
    recalled = runner.recall_cognitive_memory("ETHERCAT_JITTER_COMPENSATED")
    assert recalled is not None and recalled["recommended_damping"] == 1.35

    # Gate 2: Symbolic Tool Boundary Blocks Direct Raw Voltage/Torque Register Write
    b2 = bytearray(b"RAW_REG_ATTACK_BUFFER")
    r2 = runner.execute_hil_cycle(
        task_id="CLOSURE-SYMBOLIC-02",
        payload={"attempt_raw_register_write": True},
        transient_buffer=b2,
    )
    assert r2["status"] == "SYMBOLIC_BOUNDARY_RAW_REGISTER_BLOCKED"
    assert r2["stateless_shm_mcp_v2"]["clamped_torque_nm"] == 0.0
    assert r2["damping_scalar"] == 1.35
    assert all(b == 0 for b in b2)

    # Gate 3: Time-Travel Checkpoint Rollback on HIL Sensor Residual Divergence (> 0.25)
    b3 = bytearray(b"TIME_TRAVEL_BUFFER")
    r3 = runner.execute_hil_cycle(
        task_id="CLOSURE-ROLLBACK-03",
        payload={"hil_sensor_residual": 0.39},
        transient_buffer=b3,
    )
    assert r3["status"] == "TIME_TRAVEL_ROLLBACK_EXECUTED"
    assert r3["shadow_sil_time_travel"]["rollback_reason"] == "HIL_RESIDUAL_DIVERGENCE_ROLLBACK"
    assert r3["damping_scalar"] == 1.35
    assert all(b == 0 for b in b3)

    # Gate 4: 50GB VRAM E-STOP + 100% Pure ASCII Check across all Spec, Diagram, and Config files
    b4 = bytearray(b"VRAM_ESTOP_BUFFER")
    r4 = runner.execute_hil_cycle(
        task_id="CLOSURE-VRAM-04",
        payload={"vram_used_gb": 51.9},
        transient_buffer=b4,
    )
    assert r4["status"] == "ESTOP_VRAM_50GB_TRIPPED"
    assert all(b == 0 for b in b4)

    root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    for rel in (
        "README.md",
        "config/task_spec.yaml",
        "docs/SPEC_60_HIL_TRIBRAIN_MCP_V2.md",
        "docs/TABLE_01_DEFENSE_MATRIX.md",
        "diagrams/01_tri_timescale_hil_topology.mmd",
        "diagrams/02_stateless_shm_mcp_seq.mmd",
        "diagrams/03_shadow_sil_time_travel_fsm.mmd",
        "diagrams/04_symbolic_boundary_watchdog.mmd",
    ):
        with open(os.path.join(root, rel), "r", encoding="utf-8") as fh:
            assert fh.read().isascii(), f"Non-ASCII detected in {rel}"

    print("[ PG-MOD-60 STEP 3 FOUR SOVEREIGN GATES ATOMIC CLOSURE 100% PASS - ZDR 0.00MB ]")


if __name__ == "__main__":
    test_four_sovereign_gates_closure()
