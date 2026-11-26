"""
Unit Tests for Canonical 4-Pillar AI Agent & Multi-Agent DAG Orchestrator.
Verifies Planning, Memory, Tool Use (Reflexion), Action/Governance (HITL & ZDR),
Multi-Agent topologies (Hierarchical/Sequential/Bot-to-Bot), and Hybrid Routing.
Strictly Pure ASCII Compliant. Line length <= 100 characters.
"""

from src.engine.canonical_agent_dag_orchestrator import CanonicalAgentDagOrchestrator


def test_canonical_4pillar_dag_and_reflexion_self_correction() -> None:
    orch = CanonicalAgentDagOrchestrator()

    # Test with tool fault injection -> triggers Reflexion & 1.35x damping from Memory Vault
    res = orch.execute_4pillar_agent_dag(
        goal="Plan Tokyo Trip and Book Flights/Hotel",
        multi_agent_mode="HIERARCHICAL",
        inject_tool_fault=True,
    )
    assert res["status"] == "ACTION_COMMITTED_OK"
    assert res["reflexion_attempts"] == 2
    assert res["damping_scalar"] == 1.35
    assert "3B_REFLEXION_PATH_CORRECTION" in res["dag_states"]
    assert "thought" in res["tao_trace"]
    assert res["zdr_verified"] is True and res["residual_mb"] == 0.00


def test_hitl_guardrail_and_multi_agent_modes() -> None:
    orch = CanonicalAgentDagOrchestrator()

    # High-risk action without human approval must pause at HITL gate
    paused = orch.execute_4pillar_agent_dag(
        goal="Execute Escrow Wire Transfer",
        multi_agent_mode="BOT_TO_BOT",
        high_risk_action=True,
        hitl_approved=False,
    )
    assert paused["status"] == "PAUSED_AWAITING_SOVEREIGN_HITL_APPROVAL"
    assert paused["residual_mb"] == 0.00

    # Hybrid compute routing checks
    offline_route = orch.select_hybrid_compute_route(
        "HIGH_FREQUENCY", requires_offline_privacy=True
    )
    assert offline_route["brain_id"] == 1
    assert offline_route["token_cost_tier"] == "ZERO_COST_OFFLINE"
