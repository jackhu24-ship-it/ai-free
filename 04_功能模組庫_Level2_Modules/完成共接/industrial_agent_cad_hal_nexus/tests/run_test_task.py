"""
PHANToM Grid - PG-MOD-59-INDUSTRIAL-AGENT-CAD-HAL-NEXUS: Two-Stage Black-Box Sandbox Stress Test
Stage 1 (Scenario A): 20 Consecutive Golden Cycles (Tri-Framework Graph + MCP 2026 HAL + AutoCAD 9-Layer Assimilation + Pre-ZDR Cognitive Recall + ZDR 0.00MB)
Stage 2 (Scenario B): 4 Chaos Sovereign Fault Injections:
  - Chaos 1: AutoGen Unbounded Debate (10 turns) & CrewAI Contract Breach -> Clamped at 3 Turns & Contract Blocked
  - Chaos 2: MCP Deprecated 'roots/list' Call & 150Nm Over-Torque Spike -> Rejected (-32001) & Clamped to 85.0Nm
  - Chaos 3: Series Fuse JEF-709J Removed from Layer 2 -> Detected Disconnected Tree (CC=3) & Blocked
  - Chaos 4: 50GB VRAM Overload -> Immediate Hardware E-STOP & 2-Pass ZDR 0.00MB
Pure ASCII Compliant per Section 3.4.24.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.runner import IndustrialAgentCadHalRunner


def run_two_stage_industrial_cad_hal_test() -> None:
    runner = IndustrialAgentCadHalRunner(vram_estop_gb=50.0)

    # =========================================================================
    # STAGE 1: 20 Consecutive Golden Cycles (Full 9-Layer CAD & HAL Convergence)
    # =========================================================================
    for i in range(20):
        buf = bytearray(f"CAD_HAL_FRAME_{i:02d}".encode("ascii"))
        res = runner.execute_industrial_cycle(
            task_id=f"IND-GOLD-{i:02d}",
            payload={
                "client_name": "CONFIDENTIAL_AUTOMOTIVE_OEM",
                "api_key": "sk-ind-cad-999",
                "proprietary_dwg_password": "dwg-pass-911976",
                "requested_torque_nm": 35.0 + i,
                "requested_voltage_v": 24.0,
                "autogen_critic_turns": 2,
                "fault_signature": "L5_PINK_BOOT_ASSIMILATED" if i < 3 else "NOMINAL",
                "damping_scalar": 1.35 if i < 3 else 1.0,
            },
            transient_buffer=buf,
        )
        assert res["status"] == "INDUSTRIAL_AGENT_CAD_HAL_SEALED"
        assert res["tri_framework"]["status"] == "TRI_FRAMEWORK_GRAPH_CONVERGED"
        assert res["mcp_industrial_hal"]["clamped_torque_nm"] <= 85.0
        assert res["autocad_9layer"]["total_layers"] == 9
        assert res["autocad_9layer"]["l2_connected_components"] == 1
        assert res["autocad_9layer"]["color_assimilation_100pct"] is True
        assert res["zdr_verified"] is True and res["residual_mb"] == 0.00
        assert "client_name" not in res["sanitized_keys"]
        assert "api_key" not in res["sanitized_keys"]
        assert "proprietary_dwg_password" not in res["sanitized_keys"]
        assert all(b == 0 for b in buf)

    recalled = runner.recall_cognitive_memory("L5_PINK_BOOT_ASSIMILATED")
    assert recalled is not None and recalled["occurrences"] == 3

    # =========================================================================
    # STAGE 2: 4 Chaos Fault & Sovereign Boundary Injections
    # =========================================================================
    # Chaos 1: AutoGen Critic Turn Runaway (10 turns -> Clamped to 3) & CrewAI Contract Breach
    c1_turns = runner.execute_industrial_cycle(
        task_id="CHAOS-AUTOGEN-01A",
        payload={"autogen_critic_turns": 10},
        transient_buffer=bytearray(b"CHAOS_1A"),
    )
    assert c1_turns["tri_framework"]["autogen_turns_executed"] == 3
    assert c1_turns["tri_framework"]["autogen_clamped"] is True
    assert c1_turns["damping_scalar"] == 1.35

    c1_contract = runner.execute_industrial_cycle(
        task_id="CHAOS-CREWAI-01B",
        payload={"inject_crewai_contract_breach": True},
        transient_buffer=bytearray(b"CHAOS_1B"),
    )
    assert c1_contract["status"] == "CREWAI_ROLE_CONTRACT_BREACH_BLOCKED"

    # Chaos 2: MCP Deprecated 'roots/list' & Over-Torque (150Nm -> Clamped to 85Nm)
    c2_mcp = runner.execute_industrial_cycle(
        task_id="CHAOS-MCP-02A",
        payload={"mcp_method": "roots/list"},
        transient_buffer=bytearray(b"CHAOS_2A"),
    )
    assert c2_mcp["status"] == "MCP_DEPRECATED_OR_STATEFUL_REJECTED"

    c2_torque = runner.execute_industrial_cycle(
        task_id="CHAOS-TORQUE-02B",
        payload={"requested_torque_nm": 150.0, "requested_voltage_v": 72.0},
        transient_buffer=bytearray(b"CHAOS_2B"),
    )
    assert c2_torque["mcp_industrial_hal"]["clamped_torque_nm"] == 85.0
    assert c2_torque["mcp_industrial_hal"]["clamped_voltage_v"] == 48.0

    # Chaos 3: Series Fuse JEF-709J Removed from Layer 2 -> Disconnected Tree Detected
    c3 = runner.execute_industrial_cycle(
        task_id="CHAOS-CAD-03",
        payload={"remove_series_fuse_from_l2": True},
        transient_buffer=bytearray(b"CHAOS_3"),
    )
    assert c3["status"] == "L2_DISCONNECTED_FUSE_MISSING"

    # Chaos 4: 50GB VRAM Overload -> Hardware E-STOP
    c4 = runner.execute_industrial_cycle(
        task_id="CHAOS-VRAM-04",
        payload={"vram_used_gb": 53.5},
        transient_buffer=bytearray(b"CHAOS_4"),
    )
    assert c4["status"] == "ESTOP_VRAM_50GB_TRIPPED"

    print("[ INDUSTRIAL AGENT CAD HAL STAGE 1 (20 GOLDEN CYCLES) & STAGE 2 (4 SOVEREIGN CHAOS GATES) 100% PASS ]")


if __name__ == "__main__":
    run_two_stage_industrial_cad_hal_test()
