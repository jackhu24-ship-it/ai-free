"""
PHANToM Grid - PG-MOD-58-KK2049-SUPER-INDIVIDUAL
Step 3: Four Sovereign Hard-Gate Atomic Closure Verification Suite.
Pure ASCII Compliant per Section 3.4.24.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.runner import Kk2049SuperIndividualRunner


def test_four_sovereign_gates_closure() -> None:
    runner = Kk2049SuperIndividualRunner(vram_estop_gb=50.0, max_loops=5)

    # Gate 1: Nominal 3-Tier Pass (4 Core Modules + 3 Topologies + Hybrid/DAG/TAO + Long-Term RAG + ZDR 0.00MB)
    b1 = bytearray(b"NOMINAL_KK2049_BUFFER")
    r1 = runner.execute_super_individual_cycle(
        task_id="CLOSURE-NOMINAL-01",
        payload={
            "client_name": "SUPER_INDIVIDUAL_HQ",
            "user_personal_habit_raw": "PRIVATE_SCHEDULE_PREF",
            "goal": "TOKYO_TRIP_AND_CAD_DELIVERY",
            "collaboration_mode": "HIERARCHICAL_SUPERVISOR",
            "fault_signature": "API_TIMEOUT_RECOVERED",
            "damping_scalar": 1.35,
        },
        transient_buffer=b1,
    )
    assert r1["status"] == "KK2049_SUPER_INDIVIDUAL_SEALED"
    assert r1["tier1_four_core_modules"]["planning"]["subtask_count"] == 4
    assert r1["tier2_multi_agent_topologies"]["hierarchical_supervisor"]["all_workers_verified"] is True
    assert len(r1["tier3_systems_engineering"]["observability_eval"]["tao_trace"]) == 3
    assert r1["tier3_systems_engineering"]["hybrid_routing"]["token_cost_usd"] == 0.00
    assert r1["residual_mb"] == 0.00
    assert all(b == 0 for b in b1)
    assert "client_name" not in r1["sanitized_keys"]
    assert "user_personal_habit_raw" not in r1["sanitized_keys"]
    recalled = runner.recall_cognitive_memory("API_TIMEOUT_RECOVERED")
    assert recalled is not None and recalled["recommended_damping"] == 1.35

    # Gate 2: Reflexion Self-Correction on Intermediate API/Tool Failure + Long-Term RAG Hit
    b2 = bytearray(b"REFLEXION_BUFFER")
    r2 = runner.execute_super_individual_cycle(
        task_id="CLOSURE-REFLEXION-02",
        payload={
            "inject_tool_failure": True,
            "fault_signature": "API_TIMEOUT_RECOVERED",
        },
        transient_buffer=b2,
    )
    assert r2["status"] == "KK2049_SUPER_INDIVIDUAL_SEALED"
    assert r2["tier1_four_core_modules"]["planning"]["reflexion_status"] == "REFLEXION_SELF_CORRECTED_FALLBACK_PATH"
    assert r2["tier1_four_core_modules"]["memory"]["long_term_rag_hit"] is True
    assert r2["damping_scalar"] == 1.35
    assert all(b == 0 for b in b2)

    # Gate 3: High-Risk Action HITL Guardrail Pause (Transfer Funds / Drop DB / External Contract)
    b3 = bytearray(b"HITL_GUARDRAIL_BUFFER")
    r3 = runner.execute_super_individual_cycle(
        task_id="CLOSURE-HITL-03",
        payload={"action_type": "TRANSFER_FUNDS"},
        transient_buffer=b3,
    )
    assert r3["status"] == "HITL_GUARDRAIL_PAUSED_FOR_COMMANDER"
    assert r3["damping_scalar"] == 1.35
    assert all(b == 0 for b in b3)

    # Gate 4: Deterministic DAG Loop Circuit Breaker (loop_count=5) & 50GB VRAM E-STOP & 100% Pure ASCII Check
    b4 = bytearray(b"DAG_LOOP_BUFFER")
    r4_loop = runner.execute_super_individual_cycle(
        task_id="CLOSURE-LOOP-04A",
        payload={"loop_count": 5},
        transient_buffer=b4,
    )
    assert r4_loop["status"] == "ESTOP_DAG_LOOP_CIRCUIT_BREAKER"
    assert all(b == 0 for b in b4)

    b4_vram = bytearray(b"VRAM_BUFFER")
    r4_vram = runner.execute_super_individual_cycle(
        task_id="CLOSURE-VRAM-04B",
        payload={"vram_used_gb": 51.2},
        transient_buffer=b4_vram,
    )
    assert r4_vram["status"] == "ESTOP_VRAM_50GB_TRIPPED"
    assert all(b == 0 for b in b4_vram)

    root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    for rel in (
        "README.md",
        "config/task_spec.yaml",
        "docs/SPEC_58_KK2049_SUPER_INDIVIDUAL.md",
        "docs/TABLE_01_DEFENSE_MATRIX.md",
        "diagrams/01_four_core_agent_modules.mmd",
        "diagrams/02_multi_agent_topologies_seq.mmd",
        "diagrams/03_deterministic_dag_fsm.mmd",
        "diagrams/04_tao_trace_and_memory_zdr.mmd",
    ):
        with open(os.path.join(root, rel), "r", encoding="utf-8") as fh:
            assert fh.read().isascii(), f"Non-ASCII detected in {rel}"

    print("[ PG-MOD-58 STEP 3 FOUR SOVEREIGN GATES ATOMIC CLOSURE 100% PASS - ZDR 0.00MB ]")


if __name__ == "__main__":
    test_four_sovereign_gates_closure()
