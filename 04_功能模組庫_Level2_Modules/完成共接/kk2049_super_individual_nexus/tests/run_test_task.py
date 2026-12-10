"""
PHANToM Grid - PG-MOD-58-KK2049-SUPER-INDIVIDUAL: Two-Stage Black-Box Sandbox Stress Test
Stage 1 (Scenario A): 20 Consecutive Golden Super-Individual Cycles rotating across all 3 Multi-Agent Topologies
  (Hierarchical Supervisor, Sequential Pipeline, Decentralized Bot-to-Bot) + Local SLM $0 Routing + TAO Trace + ZDR 0.00MB
Stage 2 (Scenario B): 4 Chaos Sovereign Fault Injections:
  - Chaos 1: API/Tool Conflict during Planning -> Reflexion Self-Correction Replan with 1.35x Damping
  - Chaos 2: High-Risk Action (DROP_DATABASE / SIGN_EXTERNAL_CONTRACT) -> Paused at 8% HITL Guardrail
  - Chaos 3: Infinite Agent Reasoning Loop (loop_count=5) -> Deterministic DAG Circuit Breaker E-STOP
  - Chaos 4: Sub-Threshold TAO Eval Score (0.79 < 0.95) -> Output Rejected & Staged into Long-Term Vault
Pure ASCII Compliant per Section 3.4.24.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.runner import Kk2049SuperIndividualRunner


def run_two_stage_kk2049_sandbox_test() -> None:
    runner = Kk2049SuperIndividualRunner(vram_estop_gb=50.0, max_loops=5)
    modes = ["HIERARCHICAL_SUPERVISOR", "SEQUENTIAL_PIPELINE", "DECENTRALIZED_BOT_TO_BOT"]

    # =========================================================================
    # STAGE 1: 20 Consecutive Golden Cycles across all 3 Multi-Agent Topologies
    # =========================================================================
    for i in range(20):
        buf = bytearray(f"KK2049_CONTEXT_WINDOW_{i:02d}".encode("ascii"))
        res = runner.execute_super_individual_cycle(
            task_id=f"KK2049-GOLD-{i:02d}",
            payload={
                "client_name": "CONFIDENTIAL_SOLO_UNICORN",
                "api_key": "sk-kk2049-secret",
                "user_personal_habit_raw": "PREFERS_MORNING_FLIGHTS",
                "collaboration_mode": modes[i % 3],
                "vendor_bot_ask_usdc": 110.0,
                "buyer_bot_bid_usdc": 90.0,
                "eval_score": 0.99,
                "fault_signature": "MCP_SCHEMA_DRIFT" if i < 3 else "NOMINAL",
                "damping_scalar": 1.35 if i < 3 else 1.0,
            },
            transient_buffer=buf,
        )
        assert res["status"] == "KK2049_SUPER_INDIVIDUAL_SEALED"
        assert res["tier2_multi_agent_topologies"]["active_topology"] == modes[i % 3]
        assert res["tier2_multi_agent_topologies"]["decentralized_bot_to_bot"]["settled_price_usdc"] == 100.0
        assert res["tier3_systems_engineering"]["hybrid_routing"]["route_target"] == "LOCAL_SLM_AND_RUST_OPERATOR_ZERO_COST"
        assert res["tier3_systems_engineering"]["observability_eval"]["eval_passed"] is True
        assert res["zdr_verified"] is True and res["residual_mb"] == 0.00
        assert "client_name" not in res["sanitized_keys"]
        assert "api_key" not in res["sanitized_keys"]
        assert "user_personal_habit_raw" not in res["sanitized_keys"]
        assert all(b == 0 for b in buf)

    recalled = runner.recall_cognitive_memory("MCP_SCHEMA_DRIFT")
    assert recalled is not None and recalled["occurrences"] == 3

    # =========================================================================
    # STAGE 2: 4 Chaos Fault & Sovereign Boundary Injections
    # =========================================================================
    # Chaos 1: Intermediate Tool Conflict -> Reflexion Replan Converges with 1.35x Damping
    c1 = runner.execute_super_individual_cycle(
        task_id="CHAOS-REFLEXION-01",
        payload={"inject_tool_failure": True},
        transient_buffer=bytearray(b"CHAOS_1"),
    )
    assert c1["status"] == "KK2049_SUPER_INDIVIDUAL_SEALED"
    assert c1["tier1_four_core_modules"]["planning"]["reflexion_status"] == "REFLEXION_SELF_CORRECTED_FALLBACK_PATH"
    assert c1["damping_scalar"] == 1.35

    # Chaos 2: High-Risk Action (DROP_DATABASE) -> Paused by HITL Guardrail
    c2 = runner.execute_super_individual_cycle(
        task_id="CHAOS-GUARDRAIL-02",
        payload={"action_type": "DROP_DATABASE"},
        transient_buffer=bytearray(b"CHAOS_2"),
    )
    assert c2["status"] == "HITL_GUARDRAIL_PAUSED_FOR_COMMANDER"

    # Chaos 3: Infinite Loop (loop_count == 5) -> Deterministic DAG Circuit Breaker
    c3 = runner.execute_super_individual_cycle(
        task_id="CHAOS-DAG-03",
        payload={"loop_count": 5},
        transient_buffer=bytearray(b"CHAOS_3"),
    )
    assert c3["status"] == "ESTOP_DAG_LOOP_CIRCUIT_BREAKER"

    # Chaos 4: Sub-Threshold TAO Eval Score (0.79 < 0.95) -> Rejected
    c4 = runner.execute_super_individual_cycle(
        task_id="CHAOS-EVAL-04",
        payload={"eval_score": 0.79},
        transient_buffer=bytearray(b"CHAOS_4"),
    )
    assert c4["status"] == "EVAL_BELOW_THRESHOLD_REJECTED"

    print("[ KK2049 SUPER-INDIVIDUAL STAGE 1 (20 GOLDEN CYCLES) & STAGE 2 (4 SOVEREIGN CHAOS GATES) 100% PASS ]")


if __name__ == "__main__":
    run_two_stage_kk2049_sandbox_test()
