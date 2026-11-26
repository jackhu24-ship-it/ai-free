"""
PHANToM Grid - PG-MOD-31-DYNAMIC-DIAGRAM: Step 3 Atomic Closure Verification
Validates 4 Hard Gates:
Gate 1: AST Node Count Compliance (1 <= N <= 60)
Gate 2: Nominal Render Performance (<= 16.6ms / 60 FPS)
Gate 3: Damping Trigger on Overload (Injects 1.35x Damping)
Gate 4: 2-Pass ZDR Memory Purge (0.00MB Residual) & WORM Receipt
Pure ASCII Compliant. Line length <= 100 chars.
"""

import json
import os
import sys

# Ensure local module directory is in sys.path
_MODULE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _MODULE_ROOT not in sys.path:
    sys.path.insert(0, _MODULE_ROOT)

from src.runner import DynamicDiagramRunner


def test_atomic_closure_gates() -> None:
    print("[RUNNING] Verifying 4 Hard Gates for PG-MOD-31-DYNAMIC-DIAGRAM...")
    runner = DynamicDiagramRunner()

    # Case A: Nominal condition (N=30)
    ast_nominal = {"nodes": [{"id": f"node_{i}"} for i in range(30)]}
    res_nominal = runner.engine.synthesize_diagram(ast_nominal, "sequence")

    # Gate 1: Node count compliance (<= 60)
    assert res_nominal["node_count"] == 30
    print(
        f" -> [GATE 1 PASS] Node Count (N={res_nominal['node_count']}) "
        "within [1, 60] limits."
    )

    # Gate 2: Nominal render performance (NOMINAL_60FPS)
    assert res_nominal["render_performance"] == "NOMINAL_60FPS"
    print(
        f" -> [GATE 2 PASS] Nominal Render Performance: "
        f"{res_nominal['render_performance']} ({res_nominal['synthesis_latency_us']}us)"
    )

    # Case B: High density overload condition (N=100 -> Damping Trigger)
    ast_overload = {"nodes": [{"id": f"node_{i}"} for i in range(100)]}
    res_overload = runner.engine.synthesize_diagram(ast_overload, "flowchart")

    # Gate 3: Damping triggered on overload (1.35x)
    assert res_overload["node_count"] == 100
    assert res_overload["active_damping_scalar"] == 1.35
    assert "PERF_WARNING" in res_overload["render_performance"]
    print(
        f" -> [GATE 3 PASS] Overload Detected (N={res_overload['node_count']}), "
        "1.35x Damping Injected."
    )

    # Case C: End-to-end pipeline run with valid JSON string
    json_str = json.dumps({"nodes": [{"id": f"item_{i}"} for i in range(20)]})
    pipe_res = runner.run_diagram_pipeline(json_str, "funnel")
    assert pipe_res["status"] == "PRODUCTION_READY_SEALED"
    assert pipe_res["governance_audit"]["zdr_purged"] is True

    # Gate 4: 2-Pass ZDR Memory Purge & WORM receipt
    audit_res = runner.engine.finalize_and_audit("TEST_DIAGRAM_01")
    assert audit_res["zdr_purged"] is True
    assert audit_res["residual_mb"] == 0.00
    assert audit_res["worm_audit_receipt"].startswith("WORM-DIAGRAM-")
    print(
        f" -> [GATE 4 PASS] 2-Pass ZDR Purge (0.00MB Residual) & "
        f"WORM Receipt: {audit_res['worm_audit_receipt']}"
    )

    print("\n[ALL 4 HARD GATES 100% PASS - DYNAMIC DIAGRAM LOCKED & PRODUCTION READY]")


if __name__ == "__main__":
    test_atomic_closure_gates()
