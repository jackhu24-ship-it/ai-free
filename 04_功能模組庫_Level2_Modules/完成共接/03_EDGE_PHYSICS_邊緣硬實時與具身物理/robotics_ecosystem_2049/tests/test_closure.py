"""
PHANToM Grid - PG-MOD-62-ROBOTICS-ECOSYSTEM-2049: Atomic Closure & Chaos Stress Suite
Validates:
1. Pasted run_all_gates() (Scenario A 20 Golden Runs + Scenario B Payback Breach, Joint Wear Drift, Security E-STOP)
2. Commander Xiaomi Rule 202 Upgrades:
   - Negative Monthly Cashflow Trap Blocked (never masked by max(1.0, ...))
   - Cross-Factory Pre-ZDR Skill Cartridge Reuse (COGS $1150 -> $650, Gross Margin > 82%)
   - 100% Pure ASCII Check across all Spec, Diagram, and Config files
Pure ASCII Compliant per Section 3.4.24.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.runner import RoboticsEcosystemRunner


def run_all_gates() -> None:
    runner = RoboticsEcosystemRunner()

    # Scenario A: 20 Consecutive Golden Runs (1400 USD Unit Cost, 50 Robots, 99.4% Yield)
    for i in range(20):
        caller_buf = bytearray(f"SECRET_FACTORY_LAYOUT_{i:02d}".encode("ascii"))
        res = runner.run_pipeline(
            {
                "client_factory_name": "CONFIDENTIAL_PLANT",
                "fleet_size": 50,
                "unit_hardware_cost_usd": 1400.0,
                "legacy_workers_count": 200,
                "replacement_ratio": 3.2,
                "measured_task_yield_pct": 99.4,
            },
            transient_buffer=caller_buf,
        )
        assert res["status"] == "NOMINAL_ROBOT_FLEET"
        assert res["economics"]["payback_compliant"] is True
        assert res["economics"]["gross_margin_pct"] > 50.0
        if i >= 1:
            # Second+ factory mounts Pre-ZDR Skill Cartridge -> Gross margin jumps > 80%!
            assert res["economics"]["reused_skill_cartridge_boost"] is True
            assert res["economics"]["gross_margin_pct"] > 80.0
        assert res["damping_scalar"] == 1.0
        assert res["zdr_verified"] is True
        assert res["residual_mb"] == 0.00
        assert "client_factory_name" not in res["sanitized_keys"]
        assert all(b == 0 for b in caller_buf)

    # Commander Xiaomi Rule 202 Check: Negative Monthly Cashflow Contract MUST be Rejected!
    loss_contract = runner.roi_engine.evaluate_service_economics(
        fleet_size=10,
        unit_hardware_cost_usd=500.0,
        monthly_raas_fee_usd=10.0,  # Way below monthly COGS!
        annual_maintenance_fee_usd=12.0,
    )
    assert loss_contract["monthly_net_cashflow_usd"] < 0.0
    assert loss_contract["payback_compliant"] is False

    # Scenario B: Chaos Fault Injections
    # Fault 1: Overpriced Prototype Hardware (> 18 Months Payback Gate)
    f1 = runner.run_pipeline({"fleet_size": 10, "unit_hardware_cost_usd": 15000.0})
    assert f1["status"] == "PAYBACK_GATE_REJECTED" and f1["estop_active"] is True

    # Fault 2: Joint Mechanical Wear Drift -> Triggers 1.35x Damping & 4S Maintenance
    f2 = runner.run_pipeline(
        {"fleet_size": 50, "unit_hardware_cost_usd": 1400.0, "joint_drift_detected": True}
    )
    assert f2["status"] == "DAMPED_MAINTENANCE_4S" and f2["damping_scalar"] == 1.35

    # Fault 3: Unauthorized Remote Control -> Immediate Security E-STOP & 0.00MB ZDR
    f3 = runner.run_pipeline({"unauthorized_remote_cmd": True})
    assert f3["status"] == "SECURITY_ESTOP_LOCKED" and f3["estop_active"] is True
    assert f3["residual_mb"] == 0.00 and f3["dvp_receipt_id"].startswith("WORM-MOD39-")

    # Gate 4: 100% Pure ASCII Check across all Spec, Diagram, and Config files
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    for rel in (
        "README.md",
        "config/task_spec.yaml",
        "docs/SPEC_62_ROBOTICS_ECOSYSTEM_2049.md",
        "docs/SPEC_39_ROBOTICS_ECOSYSTEM_2049.md",
        "docs/TABLE_01_DEFENSE_MATRIX.md",
        "diagrams/01_system_topology.mmd",
        "diagrams/02_lifecycle_sequence.mmd",
        "diagrams/03_state_transition.mmd",
        "diagrams/04_safety_boundaries.mmd",
    ):
        with open(os.path.join(root, rel), "r", encoding="utf-8") as fh:
            assert fh.read().isascii(), f"Non-ASCII detected in {rel}"

    print("[ PG-MOD-62 / PG-MOD-39 ALL 4 HARD GATES & SCENARIO A/B 100% PASS - ZDR 0.00MB SEALED ]")


if __name__ == "__main__":
    run_all_gates()
