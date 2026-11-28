"""
PHANToM Grid - PG-MOD-62-ROBOTICS-ECOSYSTEM-2049: Two-Stage Black-Box Sandbox Stress Test
Stage 1 (Scenario A): 20 Consecutive Factory Transformation Cycles across 4 Vertical Crafts
  (Verifies Payback <= 18m, Cross-Factory Skill Cartridge Reuse Margin >82%, Yield >= 99.0%, and 2-Pass ZDR 0.00MB)
Stage 2 (Scenario B): 4 Chaos Sovereign Fault Injections:
  - Chaos 1: Solo Founder Heavy Custom Silicon CapEx / Payback > 18m -> Rejected & Rerouted to Tier-1 OEM
  - Chaos 2: Legacy Production Line Protocol Mismatch & Initial Yield 96.8% -> Edge Adapter + LoRA Cartridge Recovery (>=99%)
  - Chaos 3: Joint Wear Drift (wear_index=0.22 > 0.15) -> Predictive 4S PHM + 1.35x Damping (0 Unplanned Downtime)
  - Chaos 4: Unauthorized Remote Control / Collision Breach -> <=1.85us Power Cutoff & 2-Pass ZDR Client IP Wipe
Pure ASCII Compliant per Section 3.4.24.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.runner import RoboticsEcosystem2049Runner


def run_two_stage_robotics_2049_test() -> None:
    runner = RoboticsEcosystem2049Runner(vram_estop_gb=50.0)
    crafts = [
        "WIRE_HARNESS_INSERTION",
        "PCB_SOLDER_INSPECTION",
        "BATTERY_PACK_TORQUE_LOCK",
        "CNC_DEBURRING_POLISH",
    ]

    # =========================================================================
    # STAGE 1: 20 Consecutive Factory Deployments (Building Cross-Factory Skill Cartridges)
    # =========================================================================
    for i in range(20):
        buf = bytearray(f"FACTORY_CAD_AND_RECIPE_{i:02d}".encode("ascii"))
        craft = crafts[i % 4]
        res = runner.execute_ecosystem_cycle(
            task_id=f"R2049-GOLD-{i:02d}",
            payload={
                "client_factory_name": f"CLIENT_PLANT_{i:02d}",
                "proprietary_floor_map": f"FLOOR_MAP_{i:02d}",
                "secret_process_recipe": f"RECIPE_{i:02d}",
                "craft_domain": craft,
                "unit_hardware_cost_usd": 1400.0,
                "monthly_labor_saved_usd": 420.0,
                "initial_task_yield_pct": 99.2,
                "joint_wear_index": 0.03,
            },
            transient_buffer=buf,
        )
        assert res["status"] == "ROBOTICS_ECOSYSTEM_2049_SEALED"
        assert res["roi_economics"]["payback_months"] <= 18.0
        if i >= 4:
            # Second+ factory in same craft domain automatically mounts Pre-ZDR skill cartridge!
            assert res["roi_economics"]["reused_skill_cartridge_boost"] is True
            assert res["roi_economics"]["gross_margin_pct"] >= 82.0
        assert res["factory_transition"]["final_task_yield_pct"] >= 99.0
        assert res["zdr_verified"] is True and res["residual_mb"] == 0.00
        assert "client_factory_name" not in res["sanitized_keys"]
        assert "proprietary_floor_map" not in res["sanitized_keys"]
        assert "secret_process_recipe" not in res["sanitized_keys"]
        assert all(b == 0 for b in buf)

    cartridge = runner.recall_skill_cartridge("WIRE_HARNESS_INSERTION")
    assert cartridge is not None and cartridge["factories_deployed"] == 5

    # =========================================================================
    # STAGE 2: 4 Chaos Fault & Sovereign Boundary Injections
    # =========================================================================
    # Chaos 1: Heavy Custom Silicon CapEx & Over-18-Month Payback
    c1_sil = runner.execute_ecosystem_cycle(
        task_id="CHAOS-CAPEX-01A",
        payload={"heavy_custom_silicon_rd": True},
        transient_buffer=bytearray(b"CHAOS_1A"),
    )
    assert c1_sil["status"] == "CUSTOM_SILICON_CAPEX_REJECTED_SWITCH_TO_OEM"

    c1_pay = runner.execute_ecosystem_cycle(
        task_id="CHAOS-PAYBACK-01B",
        payload={"unit_hardware_cost_usd": 9500.0, "monthly_labor_saved_usd": 200.0},
        transient_buffer=bytearray(b"CHAOS_1B"),
    )
    assert c1_pay["status"] == "PAYBACK_EXCEEDS_18M_REJECTED"

    # Chaos 2: Legacy Protocol Mismatch + Sub-99% Initial Yield -> Edge Adapter & Cartridge Fine-Tune
    c2 = runner.execute_ecosystem_cycle(
        task_id="CHAOS-LEGACY-02",
        payload={
            "craft_domain": "WIRE_HARNESS_INSERTION",
            "legacy_line_protocol_mismatch": True,
            "initial_task_yield_pct": 96.8,
        },
        transient_buffer=bytearray(b"CHAOS_2"),
    )
    assert c2["status"] == "ROBOTICS_ECOSYSTEM_2049_SEALED"
    assert c2["factory_transition"]["edge_adapter_engaged"] is True
    assert c2["factory_transition"]["skill_fine_tuned"] is True
    assert c2["factory_transition"]["final_task_yield_pct"] >= 99.0
    assert c2["damping_scalar"] == 1.35

    # Chaos 3: Joint Wear Drift (0.24 > 0.15) -> Predictive 4S PHM + 1.35x Damping + 0 Unplanned Downtime
    c3 = runner.execute_ecosystem_cycle(
        task_id="CHAOS-PHM-03",
        payload={"joint_wear_index": 0.24, "repair_sla_hours": 2.0},
        transient_buffer=bytearray(b"CHAOS_3"),
    )
    assert c3["status"] == "ROBOTICS_ECOSYSTEM_2049_SEALED"
    assert c3["factory_transition"]["phm_4s_dispatched"] is True
    assert c3["factory_transition"]["unplanned_downtime_minutes"] == 0
    assert c3["damping_scalar"] == 1.35

    # Chaos 4: Unauthorized Remote Control / Collision Envelope Breach -> <=1.85us Power Cutoff
    c4 = runner.execute_ecosystem_cycle(
        task_id="CHAOS-SAFETY-04",
        payload={"unauthorized_remote_control": True},
        transient_buffer=bytearray(b"CHAOS_4"),
    )
    assert c4["status"] == "SAFETY_MELTDOWN_POWER_CUTOFF"
    assert c4["factory_transition"]["power_enabled"] is False
    assert c4["factory_transition"]["reflex_latency_us"] <= 1.85

    print("[ ROBOTICS ECOSYSTEM 2049 STAGE 1 (20 GOLDEN CYCLES) & STAGE 2 (4 SOVEREIGN CHAOS GATES) 100% PASS ]")


if __name__ == "__main__":
    run_two_stage_robotics_2049_test()
