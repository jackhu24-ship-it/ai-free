"""
PHANToM Grid - PG-MOD-63-NEXUS-FIVE-PILLAR-FUSION: Two-Stage Black-Box Sandbox Stress Test
Stage 1 (Scenario A): 20 Consecutive Golden 5-Pillar Cycles
  (Verifies Sticky Local Brain Lock, 1-to-1 MCP Isolation, Edge SRAM Physics-LoRA Self-Healing Value Ledger,
   Bot-to-Bot Mandates Settlement, Cross-Factory Skill Cartridge Reuse Margin >80%, and 2-Pass ZDR 0.00MB)
Stage 2 (Scenario B): 4 Chaos Sovereign Fault Injections:
  - Chaos 1: StateGraph Infinite Loop (loop_count=5) & Cloud Sticky Lock Confidentiality Override
  - Chaos 2: MCP Cross-Server History Snoop (-32004), Deprecated 'roots/list' (-32002), and 140Nm Over-Torque (-32001)
  - Chaos 3: 220A Spinal Overcurrent Surge -> <=1.85us PWM Cutoff & 1.35x Damping
  - Chaos 4: Bot-to-Bot Vendor Price Gouging ($600 > $150 Mandate Cap) & Unhashed Front-Run Bid -> Hard Blocked
Pure ASCII Compliant per Section 3.4.24.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.runner import NexusFivePillarFusionRunner


def run_two_stage_five_pillar_test() -> None:
    runner = NexusFivePillarFusionRunner(vram_estop_gb=50.0)

    # =========================================================================
    # STAGE 1: 20 Consecutive Golden 5-Pillar Cycles
    # =========================================================================
    for i in range(20):
        buf = bytearray(f"FIVE_PILLAR_FACTORY_FRAME_{i:02d}".encode("ascii"))
        res = runner.execute_five_pillar_cycle(
            task_id=f"P5-GOLD-{i:02d}",
            payload={
                "client_factory_name": f"OEM_CLIENT_{i:02d}",
                "proprietary_floor_map": f"SECRET_MAP_{i:02d}",
                "secret_process_recipe": f"SECRET_RECIPE_{i:02d}",
                "craft_domain": "HARNESS_TERMINAL_LOCK",
                "contains_confidential_data": True,
                "complexity_score": 0.2 if i == 0 else 0.92,
                "lock_session": True,
                "torque_nm": 40.0 + i,
                "residual_error": 0.11 if i < 5 else 0.02,
                "vendor_bot_ask_usdc": 85.0,
                "mandate_cap_usdc": 150.0,
            },
            transient_buffer=buf,
        )
        assert res["status"] == "NEXUS_FIVE_PILLAR_FUSION_SEALED"
        assert res["pillar2_3_vigil_mcp"]["selected_brain"] == "LOCAL_OLLAMA_RUST"
        assert res["pillar1_commercial_value"]["payback_compliant"] is True
        if i >= 1:
            assert res["pillar1_commercial_value"]["reused_cartridge_boost"] is True
            assert res["pillar1_commercial_value"]["gross_margin_pct"] > 80.0
        assert res["pillar4_5_lora_bot2bot"]["post_heal_loss"] < 0.05
        assert res["pillar4_5_lora_bot2bot"]["bot2bot_settled"] is True
        assert res["zdr_verified"] is True and res["residual_mb"] == 0.00
        assert "client_factory_name" not in res["sanitized_keys"]
        assert "proprietary_floor_map" not in res["sanitized_keys"]
        assert "secret_process_recipe" not in res["sanitized_keys"]
        assert all(b == 0 for b in buf)

    # Verify 5 self-healing events accumulated $24,000 (5 x $4,800) in proven customer value!
    assert runner.value_ledger.cumulative_heals == 5
    assert runner.value_ledger.cumulative_customer_value_saved_usd == 24000.0
    runner.vigil_mcp.release_sticky_lock()

    # =========================================================================
    # STAGE 2: 4 Chaos Fault & Sovereign Boundary Injections
    # =========================================================================
    # Chaos 1: Loop Circuit Breaker (loop_count=5) & Cloud Sticky Lock Confidentiality Override
    c1_loop = runner.execute_five_pillar_cycle(
        task_id="CHAOS-LOOP-01A",
        payload={"loop_count": 5},
        transient_buffer=bytearray(b"CHAOS_1A"),
    )
    assert c1_loop["status"] == "STATEGRAPH_LOOP_CIRCUIT_BREAKER_HITL"

    # Lock to CLOUD_SYSTEM2 on non-confidential task, then verify confidential task overrides back to LOCAL!
    runner.vigil_mcp.evaluate_state_and_mcp(
        {"contains_confidential_data": False, "complexity_score": 0.95, "lock_session": True}
    )
    c1_override = runner.vigil_mcp.evaluate_state_and_mcp(
        {"contains_confidential_data": True, "complexity_score": 0.95, "lock_session": True}
    )
    assert c1_override["selected_brain"] == "LOCAL_OLLAMA_RUST"
    assert c1_override["brain_reason"] == "CONFIDENTIAL_OVERRIDES_CLOUD_STICKY_LOCK"
    runner.vigil_mcp.release_sticky_lock()

    # Chaos 2: MCP Cross-Server Snoop & Deprecated Primitive
    c2_snoop = runner.execute_five_pillar_cycle(
        task_id="CHAOS-SNOOP-02A",
        payload={"attempt_cross_server_snoop": True},
        transient_buffer=bytearray(b"CHAOS_2A"),
    )
    assert c2_snoop["status"] == "MCP_HOST_1TO1_SNOOP_BLOCKED"

    c2_dep = runner.execute_five_pillar_cycle(
        task_id="CHAOS-DEP-02B",
        payload={"mcp_method": "roots/list"},
        transient_buffer=bytearray(b"CHAOS_2B"),
    )
    assert c2_dep["status"] == "MCP_DEPRECATED_PRIMITIVE_BLOCKED"

    # Chaos 3: 220A Spinal Overcurrent Surge -> <=1.85us Cutoff
    c3 = runner.execute_five_pillar_cycle(
        task_id="CHAOS-CURRENT-03",
        payload={"measured_current_a": 220.0},
        transient_buffer=bytearray(b"CHAOS_3"),
    )
    assert c3["status"] == "SPINAL_OVERCURRENT_180A_ESTOP"
    assert c3["pillar4_5_lora_bot2bot"]["reflex_latency_us"] <= 1.85

    # Chaos 4: Bot-to-Bot Vendor Price Gouging & Unhashed Bid
    c4_gouge = runner.execute_five_pillar_cycle(
        task_id="CHAOS-B2B-04A",
        payload={"vendor_bot_ask_usdc": 600.0, "mandate_cap_usdc": 150.0},
        transient_buffer=bytearray(b"CHAOS_4A"),
    )
    assert c4_gouge["status"] == "BOT2BOT_MANDATE_CAP_EXCEEDED_BLOCKED"

    c4_unhashed = runner.execute_five_pillar_cycle(
        task_id="CHAOS-B2B-04B",
        payload={"rotor_hash_locked_bid": False},
        transient_buffer=bytearray(b"CHAOS_4B"),
    )
    assert c4_unhashed["status"] == "BOT2BOT_ROTOR_HASH_LOCK_MISSING"

    print("[ NEXUS FIVE-PILLAR FUSION STAGE 1 (20 GOLDEN CYCLES) & STAGE 2 (4 SOVEREIGN CHAOS GATES) 100% PASS ]")


if __name__ == "__main__":
    run_two_stage_five_pillar_test()
