"""
Test Suite for PG-MOD-52-TOOL-GENESIS: Autonomous Tool Genesis & FastMCP Hot-Mount
Verifies capability gap detection, sandbox stamping, 4 hard gates, and dynamic MCP mount.
Strictly Pure ASCII Compliant per Section 3.4.24. Line length <= 100 characters.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

GENESIS_SRC = ROOT / "04_功能模組庫_Level2_Modules" / "autonomous_tool_genesis" / "src"
if str(GENESIS_SRC) not in sys.path:
    sys.path.insert(0, str(GENESIS_SRC))

from autonomous_tool_genesis_engine import AutonomousToolGenesisEngine  # noqa: E402


def test_detect_capability_gap_and_covered():
    engine = AutonomousToolGenesisEngine()

    # 1. Covered query
    res_covered = engine.detect_capability_gap("Please inspect kicad_pcb layout and vram_breaker")
    assert res_covered["status"] == "CAPABILITY_COVERED"
    assert res_covered["gap_detected"] is False

    # 2. Novel unknown domain
    res_gap = engine.detect_capability_gap("Need high-speed non-newtonian fluid damping model")
    assert res_gap["status"] == "GAP_DETECTED"
    assert res_gap["gap_detected"] is True
    assert res_gap["missing_domain"] == "NON_NEWTONIAN_FLUID_DYNAMICS"
    assert res_gap["suggested_candidate_tag"] == "genesis_non_newtonian_fluid_dynamics"


def test_synthesize_spec_blueprint():
    engine = AutonomousToolGenesisEngine()
    gap = engine.detect_capability_gap("Compute custom quantum annealing routing")
    bp = engine.synthesize_spec_blueprint(gap)

    assert bp["status"] == "SPEC_BLUEPRINT_STAMPED"
    assert bp["spec_ready_for_sandbox"] is True
    assert bp["spec_metadata"]["table_01_boundaries"]["max_latency_us"] == 1.85
    assert bp["spec_metadata"]["table_01_boundaries"]["vram_limit_gb"] == 50.0


def test_sandbox_stamping_and_gate_verification():
    engine = AutonomousToolGenesisEngine()
    gap = engine.detect_capability_gap("Proprietary fluid solver")
    bp = engine.synthesize_spec_blueprint(gap)
    candidate = engine.stamp_sandbox_candidate(bp)

    assert candidate["status"] == "SANDBOX_CANDIDATE_STAMPED"
    assert candidate["sandbox_isolated"] is True
    assert "class" in candidate["synthesized_source"]
    assert "def test_" in candidate["synthesized_test"]

    # Run blackbox verification gate
    gate = engine.run_sandbox_verification_gate(candidate)
    assert gate["status"] == "GATE_VERIFIED_PASS"
    assert gate["gate_1_syntax"] == "PASS"
    assert gate["gate_2_deterministic_latency_us"] <= 1.85
    assert gate["gate_3_vram_limit_gb"] == 50.0
    assert gate["all_gates_cleared"] is True


def test_dynamic_mcp_hot_mount():
    engine = AutonomousToolGenesisEngine()
    initial_count = len(engine.KNOWN_CAPABILITIES)

    gap = engine.detect_capability_gap("Novel CAN-FD bus analyzer")
    bp = engine.synthesize_spec_blueprint(gap)
    candidate = engine.stamp_sandbox_candidate(bp)
    gate = engine.run_sandbox_verification_gate(candidate)

    mount_res = engine.hot_mount_mcp_tool(gate)
    assert mount_res["status"] == "HOT_MOUNT_SUCCESS"
    assert mount_res["mcp_descriptor"]["protocol_version"] == "2026-07-28"
    assert mount_res["nexus_hub_accessible"] is True
    assert len(engine.KNOWN_CAPABILITIES) == initial_count + 1


def test_full_genesis_pipeline_and_zdr():
    engine = AutonomousToolGenesisEngine()

    gap = engine.detect_capability_gap("Advanced thermal optics interference")
    bp = engine.synthesize_spec_blueprint(gap)
    candidate = engine.stamp_sandbox_candidate(bp)
    gate = engine.run_sandbox_verification_gate(candidate)
    mount = engine.hot_mount_mcp_tool(gate)
    assert mount["status"] == "HOT_MOUNT_SUCCESS"

    # Execute 2-Pass ZDR
    zdr = engine.execute_2pass_zdr()
    assert zdr["status"] == "ZDR_PURGE_SUCCESSFUL"
    assert zdr["passes_executed"] == 2
    assert zdr["memory_residual_mb"] == 0.00
    assert zdr["worm_receipt"].startswith("WORM-MOD52-GENESIS-")
