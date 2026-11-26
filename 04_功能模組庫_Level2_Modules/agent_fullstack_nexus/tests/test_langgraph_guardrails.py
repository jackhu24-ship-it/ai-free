"""
PHANToM Grid - PG-MOD-61-AGENT-FULLSTACK-NEXUS
Dedicated Test Suite 1: test_langgraph_guardrails.py
Verifies loop_count >= 5 circuit breaker, interrupt_before=['human_gate'], and Dual-Threshold Physics-LoRA routing.
Pure ASCII Compliant.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.orchestrator.langgraph_state_machine import DeterministicLangGraphEngine


def test_langgraph_guardrails() -> None:
    engine = DeterministicLangGraphEngine(max_loops=5)

    # 1. Nominal execution (residual=0.02 <= 0.05) -> END in 1 loop
    r_nom = engine.run_graph("LG-01", {"residual_error": 0.02})
    assert r_nom["terminal_node"] == "END"
    assert r_nom["state"]["loop_count"] == 1

    # 2. Commander Xiaomi Upgrade: Moderate drift (0.12) healed in 50Hz Physics-LoRA without extra planner loop
    r_lora = engine.run_graph("LG-02", {"residual_error": 0.12})
    assert r_lora["terminal_node"] == "END"
    assert r_lora["state"]["healed_by_lora"] is True
    assert r_lora["state"]["loop_count"] == 1
    assert r_lora["state"]["residual_error"] < 0.05

    # 3. Infinite loop guard (initial_loop_count=4 -> loop_count=5 -> human_gate interrupt)
    r_loop = engine.run_graph("LG-03", {"initial_loop_count": 4})
    assert r_loop["terminal_node"] == "human_gate"
    assert r_loop["interrupted_for_hitl"] is True


if __name__ == "__main__":
    test_langgraph_guardrails()
    print("[ TEST_LANGGRAPH_GUARDRAILS 100% PASS ]")
