"""
PHANToM Grid - PG-MOD-42-AUTOCAD-COMPONENT-ENGINE: Gate 2 Sandbox Stress Runner
Executes:
  - Scenario A: 20 consecutive nominal CAD component extraction & synthesis cycles
  - Scenario B: 4 Chaos Fault Injections (Unfrozen DWG, Shell Injection, 54GB VRAM Spike, Geometric Drift)
Pure ASCII Compliant.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.runner import AutoCADComponentRunner


def run_gate2_sandbox_stress() -> None:
    runner = AutoCADComponentRunner()

    # Scenario A: 20 Consecutive Golden Nominal Cycles
    for cycle in range(20):
        res = runner.execute_pipeline(
            {
                "file_name": f"911976_CYCLE_{cycle:02d}_FROZEN.dxf",
                "is_readonly": True,
                "overlap_detected": False,
                "geometric_residual": 0.04,
                "blocks": [
                    {"name": "TITLE_BLOCK_A3", "layer": "FRAME", "coords": [0.0, 0.0, 0.0]},
                    {"name": "MOTOR_FLANGE_80", "layer": "MECH", "coords": [120.0, 85.0, 15.0]},
                ],
            },
            current_vram_gb=18.5,
        )
        assert res["status"] == "AUTOCAD_COMPONENT_SUCCESS"
        assert res["damping_scalar"] == 1.0
        assert res["zdr_verified"] is True
        assert res["residual_mb"] == 0.00

    # Scenario B: 4 Chaos Fault Injections
    # Chaos 1: Unfrozen Source File
    c1 = runner.execute_pipeline(
        {"file_name": "UNFROZEN_DRAFT.dwg", "is_readonly": False, "blocks": [{"name": "X"}]}
    )
    assert c1["status"] == "CIRCUIT_BREAKER_TRIPPED" and c1["zdr_verified"] is True

    # Chaos 2: Command Injection in LISP Op
    c2 = runner.execute_pipeline(
        {
            "file_name": "SAFE_FROZEN.dxf",
            "is_readonly": True,
            "lisp_ops": ["EXPORT_BOM; rm -rf /"],
            "blocks": [{"name": "X"}],
        }
    )
    assert c2["status"] == "CIRCUIT_BREAKER_TRIPPED" and c2["error_type"] == "SecurityViolationError"

    # Chaos 3: 54.0 GB VRAM Spike (> 50.0 GB Hard Limit)
    c3 = runner.execute_pipeline(
        {
            "file_name": "MASSIVE_ASM_FROZEN.dxf",
            "is_readonly": True,
            "blocks": [{"name": "TURBINE_CORE"}],
        },
        current_vram_gb=54.0,
    )
    assert c3["status"] == "CIRCUIT_BREAKER_TRIPPED" and c3["error_type"] == "VramFuseTrippedError"

    # Chaos 4: Severe Geometric Divergence (0.48 > 0.25) -> 1.35x Damping Recovery
    c4 = runner.execute_pipeline(
        {
            "file_name": "DRIFT_FIXTURE_FROZEN.dxf",
            "is_readonly": True,
            "geometric_residual": 0.48,
            "blocks": [{"name": "JIG_PIN", "coords": [27.0, 54.0, 0.0]}],
        },
        current_vram_gb=22.0,
    )
    assert c4["status"] == "AUTOCAD_COMPONENT_SUCCESS"
    assert c4["damping_scalar"] == 1.35
    assert c4["zdr_verified"] is True

    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")


if __name__ == "__main__":
    run_gate2_sandbox_stress()
