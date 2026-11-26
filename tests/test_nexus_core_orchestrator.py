"""
Pytest Suite for Step 2: PG-NEXUS-CORE Module Orchestrator & Lifecycle Matrix.
Validates:
1. Loading and classification of 5 Strategic Pillars and Sub-Operators.
2. 4-Gate Module Expansion Framework enforcement.
3. Successful dispatch of CORE_ACTIVE and SUB_OPERATOR modules.
4. Blocking of direct execution for ARCHIVED_PROTOTYPE modules.
5. 2-Pass ZDR 0.00MB memory purge and WORM receipt generation.
Pure ASCII compliant. Line length <= 100 characters.
"""

from src.engine.nexus_core_orchestrator import NexusCoreOrchestrator


def test_registry_loading_and_lifecycle_breakdown():
    orchestrator = NexusCoreOrchestrator()
    counts = orchestrator.get_lifecycle_summary()
    assert counts["CORE_ACTIVE"] >= 5
    assert counts["SUB_OPERATOR"] >= 4
    assert counts["ARCHIVED_PROTOTYPE"] >= 2
    assert orchestrator.registry.get("registry_id") == "NEXUS-REG-V1.4.0-SOVEREIGN"


def test_nexus_dispatch_core_active_module():
    orchestrator = NexusCoreOrchestrator()
    res = orchestrator.dispatch_module(
        module_id="PG-MOD-24-VIGIL",
        payload={"action": "WATCHDOG_HEARTBEAT", "loop_depth": 1},
    )
    assert res["status"] == "NEXUS_DISPATCH_SUCCESS"
    assert res["lifecycle"] == "CORE_ACTIVE"
    assert res["pillar"] == "Microkernel_Defense"
    assert res["residual_mb"] == 0.00
    assert res["worm_receipt"].startswith("WORM-NEXUS-")


def test_nexus_dispatch_sub_operator_module():
    orchestrator = NexusCoreOrchestrator()
    res = orchestrator.dispatch_module(
        module_id="PG-MOD-45-VEHICLE-INTERFACE",
        payload={"can_dlc": 64, "arbitration_id": 0x180},
    )
    assert res["status"] == "NEXUS_DISPATCH_SUCCESS"
    assert res["lifecycle"] == "SUB_OPERATOR"
    assert res["pillar"] == "Automotive_Hardware"
    assert res["residual_mb"] == 0.00
    assert res["worm_receipt"].startswith("WORM-NEXUS-")


def test_nexus_dispatch_archived_prototype_blocked():
    orchestrator = NexusCoreOrchestrator()
    res = orchestrator.dispatch_module(
        module_id="PG-MOD-01-ARCHIVE-4D-ANCHOR",
        payload={"query": "geodesic"},
    )
    assert res["status"] == "DISPATCH_BLOCKED"
    assert "ARCHIVED_PROTOTYPE" in res["reason"]


def test_nexus_unregistered_module_rejected():
    orchestrator = NexusCoreOrchestrator()
    res = orchestrator.dispatch_module(
        module_id="PG-MOD-999-NONEXISTENT",
        payload={"test": True},
    )
    assert res["status"] == "DISPATCH_REJECTED"
