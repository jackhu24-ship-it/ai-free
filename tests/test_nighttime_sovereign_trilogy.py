"""
Unit Tests for Nighttime Autonomous Sovereign Trilogy (2026-07-28 Spec):
1. FrameworkCapabilityAbsorber (LangGraph Typed StateGraph + vigil_router, CrewAI A2A, AG2)
2. McpBidirectionalProtocolEngine (MCP 2026-07-28 server/discover, _meta, deprecated sampling/roots)
3. IndustrialAgentPlcCanBridge (3-Tier Multi-Timescale, Physics-LoRA r=4/alpha=8, VRAM Mutex, PLC)
Strictly Pure ASCII Compliant. Line length <= 100 characters.
"""

from src.engine.framework_capability_absorber import FrameworkCapabilityAbsorber
from src.engine.industrial_agent_plc_can_bridge import IndustrialAgentPlcCanBridge
from src.engine.mcp_bidirectional_protocol_engine import (
    McpBidirectionalProtocolEngine,
)


def test_pillar1_langgraph_vigil_router_and_crewai_a2a() -> None:
    absorber = FrameworkCapabilityAbsorber()

    # 1. LangGraph Typed StateGraph + vigil_router branches
    ok_flow = absorber.run_langgraph_typed_state_machine(
        "Nominal Task", initial_residual_error=0.02
    )
    assert ok_flow["routed_to"] == "end"

    replan_flow = absorber.run_langgraph_typed_state_machine(
        "High Residual Task", initial_residual_error=0.12
    )
    assert replan_flow["routed_to"] == "planner"

    loop_fuse = absorber.run_langgraph_typed_state_machine("Deep Loop Task", starting_loop_count=4)
    assert loop_fuse["routed_to"] == "human_gate"
    assert loop_fuse["interrupted_for_hitl"] is True

    # 2. Checkpointing & time-travel rollback
    chk = absorber.save_graph_checkpoint("NODE_2_STAGING", {"step": 2, "vram_gb": 12.0})
    assert chk["saved"] is True
    rb = absorber.time_travel_rollback("NODE_2_STAGING")
    assert rb["status"] == "TIME_TRAVEL_ROLLBACK_OK"

    # 3. CrewAI role delegation with A2A interop & 2-Pass ZDR
    crew = absorber.execute_crewai_role_delegation(
        "OFFICE_1_KERNEL_PIONEER", "Optimize SRAM kernel", "sram_latency_us"
    )
    assert crew["a2a_protocol"] == "A2A_INTEROP_ENABLED"
    assert crew["zdr_verified"] is True and crew["residual_mb"] == 0.00


def test_pillar2_mcp_2026_07_28_stateless_discover_and_torque_gate() -> None:
    mcp = McpBidirectionalProtocolEngine()

    # 1. server/discover with _meta capability negotiation
    disc = mcp.handle_jsonrpc_request(
        "server/discover",
        {"_meta": {"client": "phantom-host"}},
        request_id=1,
    )
    assert disc["result"]["protocolVersion"] == "2026-07-28"
    assert disc["result"]["isolation_mode"] == "1_TO_1_STDIO_SANDBOX"

    # 2. Read-only resource telemetry://motor/status
    res_read = mcp.handle_jsonrpc_request(
        "resources/read", {"uri": "telemetry://motor/status"}, request_id=2
    )
    assert "torque_nm" in res_read["result"]["contents"][0]["text"]

    # 3. Tool call set_target_torque: valid (<=85Nm) vs violation (>85Nm -> -32001)
    ok_torque = mcp.handle_jsonrpc_request(
        "tools/call",
        {"name": "set_target_torque", "arguments": {"torque_nm": 65.0}},
        request_id=3,
    )
    assert "committed" in ok_torque["result"]["content"][0]["text"]

    bad_torque = mcp.handle_jsonrpc_request(
        "tools/call",
        {"name": "set_target_torque", "arguments": {"torque_nm": 92.0}},
        request_id=4,
    )
    assert bad_torque["error"]["code"] == -32001

    # 4. Deprecated sampling/* and roots/* rejected per 2026-07-28 spec
    dep_sample = mcp.handle_jsonrpc_request("sampling/createMessage", {}, request_id=5)
    assert "DEPRECATED_IN_MCP_2026_07_28" in dep_sample["error"]["message"]
    assert dep_sample["zdr_verified"] is True and dep_sample["residual_mb"] == 0.00


def test_pillar3_three_tier_physics_lora_and_vram_mutex() -> None:
    bridge = IndustrialAgentPlcCanBridge(hardware_mode="SIL_MOCK")

    # 1. Residual e(t) = |1.25 - 1.00| = 0.25 > 0.05 triggers Physics-LoRA (r=4, alpha=8)
    healed = bridge.execute_industrial_agent_command(
        agent_intent="Compensate Thermal Drift on 6-DOF Arm",
        requested_joint_torques_nm=[30.0, 25.0, 18.0, 12.0, 8.0, 5.0],
        predicted_y_hat=1.00,
        measured_y=1.25,
        simulated_vram_gb=48.5,  # >=48GB warning watermark -> 1.35x damping
    )
    assert healed["physics_lora_healing"]["healing_triggered"] is True
    assert healed["physics_lora_healing"]["lora_rank"] == 4
    assert healed["physics_lora_healing"]["lora_alpha"] == 8
    assert healed["physics_lora_healing"]["converged_loss"] < 0.05
    assert healed["vram_arbitration"]["ollama_keep_alive"] == 0
    assert healed["vram_arbitration"]["vram_warning_48gb"] is True
    assert healed["damping_scalar"] == 1.35
    assert healed["reflex_latency_us"] <= 1.85
    assert healed["zdr_verified"] is True and healed["residual_mb"] == 0.00
