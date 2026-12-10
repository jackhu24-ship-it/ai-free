"""
PHANToM Grid - PG-MOD-63-NEXUS-FIVE-PILLAR-FUSION
Step 3: Four Sovereign Hard-Gate Atomic Closure Verification Suite.
Pure ASCII Compliant per Section 3.4.24.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.runner import NexusFivePillarFusionRunner


def test_four_sovereign_gates_closure() -> None:
    runner = NexusFivePillarFusionRunner(vram_estop_gb=50.0)

    # Gate 1: 5-Pillar Nominal + Edge Physics-LoRA Self-Healing Value Proof ($4,800 Saved Logged!)
    b1 = bytearray(b"SECRET_CLIENT_HARNESS_IP_01")
    r1 = runner.execute_five_pillar_cycle(
        task_id="CLOSURE-5PILLAR-01",
        payload={
            "client_factory_name": "TGB_HARNESS_PLANT",
            "proprietary_floor_map": "FLOOR_CAD_911976",
            "craft_domain": "AUTOMOTIVE_HARNESS_ROUTING",
            "residual_error": 0.12,
            "torque_nm": 48.0,
            "vendor_bot_ask_usdc": 90.0,
            "mandate_cap_usdc": 150.0,
        },
        transient_buffer=b1,
    )
    assert r1["status"] == "NEXUS_FIVE_PILLAR_FUSION_SEALED"
    assert r1["pillar1_commercial_value"]["payback_compliant"] is True
    assert r1["pillar1_commercial_value"]["self_healing_value_proof"]["event_healed"] is True
    assert r1["pillar1_commercial_value"]["self_healing_value_proof"]["event_loss_prevented_usd"] == 4800.0
    assert r1["pillar4_5_lora_bot2bot"]["post_heal_loss"] < 0.05
    assert r1["pillar4_5_lora_bot2bot"]["bot2bot_settled"] is True
    assert r1["residual_mb"] == 0.00
    assert all(b == 0 for b in b1)
    assert "client_factory_name" not in r1["sanitized_keys"]
    assert "proprietary_floor_map" not in r1["sanitized_keys"]

    # Gate 2: MCP 1-to-1 Cross-Server Snoop & 85Nm Torque Gate
    b2 = bytearray(b"MCP_SNOOP_BUF")
    r2_snoop = runner.execute_five_pillar_cycle(
        task_id="CLOSURE-MCP-02A",
        payload={"attempt_cross_server_snoop": True},
        transient_buffer=b2,
    )
    assert r2_snoop["status"] == "MCP_HOST_1TO1_SNOOP_BLOCKED"
    assert all(b == 0 for b in b2)

    b2_torq = bytearray(b"MCP_TORQ_BUF")
    r2_torq = runner.execute_five_pillar_cycle(
        task_id="CLOSURE-MCP-02B",
        payload={"torque_nm": 110.0},
        transient_buffer=b2_torq,
    )
    assert r2_torq["status"] == "MCP_TORQUE_85NM_HARD_GATE_VIOLATION"
    assert all(b == 0 for b in b2_torq)

    # Gate 3: Bot-to-Bot Price Gouging (> Mandate Cap) & Unhashed Bid Interception
    b3 = bytearray(b"BOT2BOT_GOUGE_BUF")
    r3 = runner.execute_five_pillar_cycle(
        task_id="CLOSURE-B2B-03",
        payload={"vendor_bot_ask_usdc": 500.0, "mandate_cap_usdc": 150.0},
        transient_buffer=b3,
    )
    assert r3["status"] == "BOT2BOT_MANDATE_CAP_EXCEEDED_BLOCKED"
    assert all(b == 0 for b in b3)

    # Gate 4: StateGraph Loop Circuit Breaker (loop_count=5) & 50GB VRAM E-STOP & 100% Pure ASCII Check
    b4 = bytearray(b"LOOP_BUF")
    r4_loop = runner.execute_five_pillar_cycle(
        task_id="CLOSURE-LOOP-04A",
        payload={"loop_count": 5},
        transient_buffer=b4,
    )
    assert r4_loop["status"] == "STATEGRAPH_LOOP_CIRCUIT_BREAKER_HITL"
    assert all(b == 0 for b in b4)

    b4_vram = bytearray(b"VRAM_BUF")
    r4_vram = runner.execute_five_pillar_cycle(
        task_id="CLOSURE-VRAM-04B",
        payload={"vram_used_gb": 52.4},
        transient_buffer=b4_vram,
    )
    assert r4_vram["status"] == "ESTOP_VRAM_50GB_TRIPPED"
    assert all(b == 0 for b in b4_vram)

    root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    for rel in (
        "README.md",
        "config/task_spec.yaml",
        "docs/SPEC_63_NEXUS_FIVE_PILLAR_FUSION.md",
        "docs/TABLE_01_DEFENSE_MATRIX.md",
        "diagrams/01_five_pillar_topology.mmd",
        "diagrams/02_five_pillar_lifecycle_seq.mmd",
        "diagrams/03_sticky_lora_b2b_fsm.mmd",
        "diagrams/04_bot2bot_mandates_zdr.mmd",
    ):
        with open(os.path.join(root, rel), "r", encoding="utf-8") as fh:
            assert fh.read().isascii(), f"Non-ASCII detected in {rel}"

    print("[ PG-MOD-63 STEP 3 FOUR SOVEREIGN GATES ATOMIC CLOSURE 100% PASS - ZDR 0.00MB ]")


if __name__ == "__main__":
    test_four_sovereign_gates_closure()
