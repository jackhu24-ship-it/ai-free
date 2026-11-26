"""
PHANToM Grid - PG-MOD-60-HIL-TRIBRAIN-MCP-V2: Two-Stage Black-Box Sandbox Stress Test
Stage 1 (Scenario A): 20 Consecutive Golden HIL Cycles rotating across CAN_FD, ETHERCAT, MODBUS, and ROS2_DDS
  (Shadow SIL Pre-Rollout + Stateless SHM MCP 2.0 + 3-Timescale Tri-Brain + Pre-ZDR Cognitive Recall + ZDR 0.00MB)
Stage 2 (Scenario B): 4 Chaos Sovereign Fault Injections:
  - Chaos 1: LLM Attempts Direct Raw Voltage/Torque Register Write -> Hard Blocked by Symbolic Tool Boundary
  - Chaos 2: Shadow SIL Collision / HIL Residual Spike (0.45 > 0.25) -> LangGraph Time-Travel Checkpoint Rollback
  - Chaos 3: VLM & Rust VRAM Overcommitment Conflict + Physics-LoRA SRAM Overflow -> keep_alive=0 Unload & 2MB Clamp
  - Chaos 4: Symbolic Waypoint Velocity (40m/s) & Torque (180Nm) Over-Limit -> Watchdog Clamped to 12m/s & 85Nm
Pure ASCII Compliant per Section 3.4.24.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.runner import HilTriBrainMcpV2Runner


def run_two_stage_hil_tribrain_test() -> None:
    runner = HilTriBrainMcpV2Runner(vram_estop_gb=50.0)
    buses = ["CAN_FD", "ETHERCAT", "MODBUS", "ROS2_DDS"]

    # =========================================================================
    # STAGE 1: 20 Consecutive Golden HIL Cycles across all 4 Industrial Buses
    # =========================================================================
    for i in range(20):
        buf = bytearray(f"HIL_SENSOR_FRAME_{i:02d}".encode("ascii"))
        res = runner.execute_hil_cycle(
            task_id=f"HIL-GOLD-{i:02d}",
            payload={
                "client_name": "SOVEREIGN_HIL_FACTORY",
                "api_key": "sk-hil-tribrain-999",
                "proprietary_process_recipe": "RECIPE_LASER_TRIM",
                "raw_vehicle_vin": f"VIN-2026-{i:04d}",
                "fieldbus_protocol": buses[i % 4],
                "move_to_waypoint": {"x": float(i), "y": float(i) * 0.5, "max_vel": 6.5},
                "requested_torque_nm": 38.0 + i,
                "hil_sensor_residual": 0.05,
                "fault_signature": "CAN_FD_BUS_NOISE_HEALED" if i < 4 else "NOMINAL",
                "damping_scalar": 1.35 if i < 4 else 1.0,
            },
            transient_buffer=buf,
        )
        assert res["status"] == "HIL_TRIBRAIN_MCP_V2_SEALED"
        assert res["tri_timescale_brain"]["fast_1000hz_rust_reflex"]["fieldbus"] == buses[i % 4]
        assert res["stateless_shm_mcp_v2"]["clamped_velocity_ms"] <= 12.0
        assert res["stateless_shm_mcp_v2"]["clamped_torque_nm"] <= 85.0
        assert res["zdr_verified"] is True and res["residual_mb"] == 0.00
        assert "client_name" not in res["sanitized_keys"]
        assert "api_key" not in res["sanitized_keys"]
        assert "proprietary_process_recipe" not in res["sanitized_keys"]
        assert "raw_vehicle_vin" not in res["sanitized_keys"]
        assert all(b == 0 for b in buf)

    recalled = runner.recall_cognitive_memory("CAN_FD_BUS_NOISE_HEALED")
    assert recalled is not None and recalled["occurrences"] == 4

    # =========================================================================
    # STAGE 2: 4 Chaos Fault & Sovereign Boundary Injections
    # =========================================================================
    # Chaos 1: Direct Raw Register Write Attempt -> Symbolic Boundary Block
    c1 = runner.execute_hil_cycle(
        task_id="CHAOS-RAW-REG-01",
        payload={"attempt_raw_register_write": True},
        transient_buffer=bytearray(b"CHAOS_1"),
    )
    assert c1["status"] == "SYMBOLIC_BOUNDARY_RAW_REGISTER_BLOCKED"

    # Chaos 2: Shadow SIL Collision Predicted -> Time-Travel Checkpoint Rollback
    c2 = runner.execute_hil_cycle(
        task_id="CHAOS-SIL-COLLISION-02",
        payload={"inject_sil_collision": True},
        transient_buffer=bytearray(b"CHAOS_2"),
    )
    assert c2["status"] == "TIME_TRAVEL_ROLLBACK_EXECUTED"
    assert c2["shadow_sil_time_travel"]["rollback_reason"] == "SHADOW_SIL_COLLISION_PREVENTED"

    # Chaos 3: VLM + Rust VRAM Collision & Physics-LoRA SRAM Overflow (5.2MB -> Clamped to 2.0MB)
    c3 = runner.execute_hil_cycle(
        task_id="CHAOS-VRAM-MUTEX-03",
        payload={"inject_vlm_vram_conflict": True, "physics_lora_sram_mb": 5.2},
        transient_buffer=bytearray(b"CHAOS_3"),
    )
    assert c3["status"] == "HIL_TRIBRAIN_MCP_V2_SEALED"
    assert c3["tri_timescale_brain"]["slow_1hz_vlm"]["vlm_force_unloaded"] is True
    assert c3["tri_timescale_brain"]["mid_50hz_physics_lora"]["sram_used_mb"] == 2.0
    assert c3["damping_scalar"] == 1.35

    # Chaos 4: Waypoint Over-Velocity (42m/s -> 12m/s) & Over-Torque (190Nm -> 85Nm) Watchdog Clamp
    c4 = runner.execute_hil_cycle(
        task_id="CHAOS-WATCHDOG-04",
        payload={
            "move_to_waypoint": {"x": 100.0, "y": 50.0, "max_vel": 42.0},
            "requested_torque_nm": 190.0,
        },
        transient_buffer=bytearray(b"CHAOS_4"),
    )
    assert c4["stateless_shm_mcp_v2"]["mcp_status"] == "WATCHDOG_ENVELOPE_CLAMPED"
    assert c4["stateless_shm_mcp_v2"]["clamped_velocity_ms"] == 12.0
    assert c4["stateless_shm_mcp_v2"]["clamped_torque_nm"] == 85.0
    assert c4["damping_scalar"] == 1.35

    print("[ HIL TRIBRAIN MCP V2 STAGE 1 (20 GOLDEN CYCLES) & STAGE 2 (4 SOVEREIGN CHAOS GATES) 100% PASS ]")


if __name__ == "__main__":
    run_two_stage_hil_tribrain_test()
