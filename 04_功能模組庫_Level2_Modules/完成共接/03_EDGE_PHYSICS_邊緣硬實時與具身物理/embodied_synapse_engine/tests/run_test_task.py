"""
PHANToM Grid - PG-MOD-EMBODIED-SYNAPSE: Step 4 Black-Box Stress Runner
Executes:
  - Scenario A: 20 consecutive nominal Dual-Brain + Proprioceptive Closed-Loop cycles
  - Scenario B: Chaos Fault Injection (VLM Timeout, Payload Wear Drift, Short-Circuit Surge, Posture Fall)
Pure ASCII Compliant.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.runner import EmbodiedSynapseRunner


def run_black_box_stress():
    runner = EmbodiedSynapseRunner(dof=7)

    # Scenario A: 20 Consecutive Golden Closed-Loop Cycles
    for step in range(20):
        res = runner.execute_cycle({
            "instruction": f"Precision grasp step {step}",
            "current_joints": [0.05 * (step % 5)] * 7,
            "measured_current_a": 42.0,
            "actual_torque_nm": 16.5,
            "base_command_torque_nm": 16.0,
            "vlm_latency_ms": 38.0,
        })
        assert res["status"] == "CLOSED_LOOP_NOMINAL"
        assert res["zdr_verified"] is True
        assert res["residual_mb"] == 0.00

    # Scenario B: Chaos Fault Injection
    # Chaos 1: System 2 VLM Latency Spike (450ms > 300ms budget) -> Non-blocking Bypass
    chaos_vlm = runner.execute_cycle({
        "instruction": "Complex reasoning under network lag",
        "current_joints": [0.1] * 7,
        "measured_current_a": 45.0,
        "actual_torque_nm": 19.0,
        "vlm_latency_ms": 450.0,
    })
    assert chaos_vlm["system2"]["status"] == "SYSTEM2_TIMEOUT_BYPASS"
    assert chaos_vlm["status"] == "CLOSED_LOOP_NOMINAL"

    # Chaos 2: Sudden Joint Friction / Payload Drift -> Edge Physics-LoRA Self-Healing
    chaos_wear = runner.execute_cycle({
        "instruction": "Lift heavy unknown object",
        "current_joints": [0.3] * 7,
        "measured_current_a": 85.0,
        "actual_torque_nm": 48.0,
        "base_command_torque_nm": 25.0,
    })
    assert chaos_wear["healing"]["self_healing_active"] is True
    assert chaos_wear["healing"]["lora_report"]["converged_loss"] < 0.05

    # Chaos 3: Phase Short-Circuit Surge (220A > 180A) -> Spinal Reflex STO
    chaos_short = runner.execute_cycle({
        "current_joints": [0.1] * 7,
        "measured_current_a": 220.0,
        "actual_torque_nm": 30.0,
    })
    assert chaos_short["status"] == "SPINAL_REFLEX_ESTOP"
    assert chaos_short["sto_engaged"] is True
    assert chaos_short["damping_scalar"] == 1.35

    # Chaos 4: External Push Causing Body Tilt > 35 deg -> Spinal Reflex STO
    chaos_tilt = runner.execute_cycle({
        "current_joints": [0.1] * 7,
        "measured_current_a": 50.0,
        "actual_torque_nm": 30.0,
        "body_tilt_deg": 42.5,
    })
    assert chaos_tilt["status"] == "SPINAL_REFLEX_ESTOP"
    assert chaos_tilt["zdr_verified"] is True

    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")


if __name__ == "__main__":
    run_black_box_stress()
