"""
Unit Tests for Hierarchical Slow/Fast Dual-Brain & 3-Line Symbolic Safety Pipeline.
Verifies MCP 3-Primitives (Resources, Tools, Prompts), Line 1 Symbolic Tool Boundary,
Line 2 Deterministic Watchdog (Envelope & 1.35x Damping), and Line 3 Privacy + ZDR.
Strictly Pure ASCII Compliant. Line length <= 100 characters.
"""

from src.engine.symbolic_dual_brain_mcp_pipeline import SymbolicDualBrainMcpPipeline


def test_mcp_resources_and_prompts_primitives() -> None:
    pipe = SymbolicDualBrainMcpPipeline()

    res_snap = pipe.query_mcp_primitive("RESOURCE", "resource://edge/sensor_snapshot")
    assert res_snap["data"]["controlled_by"] == "APPLICATION_READ_ONLY"

    prompt_sop = pipe.query_mcp_primitive("PROMPT", "prompt://sop/precision_harness_pick")
    assert prompt_sop["data"]["controlled_by"] == "USER_EXPLICIT_TRIGGER"


def test_line1_symbolic_tool_boundary_blocks_raw_register_poke() -> None:
    pipe = SymbolicDualBrainMcpPipeline()

    # Attempt direct raw voltage / MMIO register write -> must be blocked by Line 1
    blocked = pipe.execute_symbolic_waypoint_tool(
        tool_name="write_raw_register",
        tool_args={"mmio_register_hex": "0x40010044", "raw_voltage_v": 48.0},
    )
    assert blocked["status"] == "LINE1_SYMBOLIC_BOUNDARY_REJECTED_RAW_HARDWARE_POKE"
    assert blocked["estop_active"] is True
    assert blocked["residual_mb"] == 0.00


def test_line2_watchdog_and_line3_privacy_zdr() -> None:
    pipe = SymbolicDualBrainMcpPipeline()

    # 1. Velocity overshoot (4.0 m/s > 2.5 m/s) -> derated by 1.35x damping
    derated = pipe.execute_symbolic_waypoint_tool(
        tool_name="move_to_waypoint",
        tool_args={"x": 0.5, "y": 0.4, "z": 0.3, "max_vel": 4.0},
        edge_telemetry={
            "joint_temp_c": 48.0,
            "proprietary_pid_kp_ki_kd": [12.5, 0.8, 0.05],
            "customer_vin_number": "VIN-SECRET-888",
        },
    )
    assert derated["status"] == "LINE2_WATCHDOG_VELOCITY_DERATED_135X"
    assert derated["damping_scalar"] == 1.35
    assert "proprietary_pid_kp_ki_kd" not in derated["sanitized_slow_brain_summary"]
    assert "customer_vin_number" not in derated["sanitized_slow_brain_summary"]
    assert derated["fast_system_latency_us"] <= 1.85
    assert derated["zdr_verified"] is True and derated["residual_mb"] == 0.00

    # 2. Out-of-envelope collision hazard (x=2.5m > 1.8m) -> immediate E-Stop
    collision = pipe.execute_symbolic_waypoint_tool(
        tool_name="move_to_waypoint",
        tool_args={"x": 2.5, "y": 0.2, "z": 0.1, "max_vel": 1.0},
    )
    assert collision["status"] == "LINE2_WATCHDOG_COLLISION_ENVELOPE_INTERCEPTED"
    assert collision["estop_active"] is True
    assert collision["residual_mb"] == 0.00
