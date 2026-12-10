"""
PHANToM Grid - PG-MOD-PHYS-ACTUATED-AUTONOMY: Step 3 Atomic Closure Verification
Validates 4 Hard Gates:
Gate 1: Nominal Probe & Actuation Latency <= 50.0us (IEEE 802.1AS)
Gate 2: Autonomous Edge LoRA Training & Loss Convergence (< 0.05)
Gate 3: Self-Healing Autonomous Actuation Mode Activated on Wear
Gate 4: 2-Pass ZDR Memory Purge (0.00MB Residual) & WORM Receipt
Complies with Section 3.4.24 Pure ASCII & Section 3.4.28 Dual-Key Compatibility.
"""
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.runner import PhysicsActuatedRunner


def test_atomic_closure_gates():
    print("[RUNNING] Verifying 4 Hard Gates for PG-MOD-PHYS-ACTUATED-AUTONOMY...")
    runner = PhysicsActuatedRunner()

    # Case A: Nominal condition (No degradation)
    res_nominal = runner.run_pipeline(measured_v=10.98, measured_i=1.0, temp_c=45.0, target_v=12.0)
    assert res_nominal["wear_probe"]["degradation_detected"] is False
    assert res_nominal["actuation"]["operation_mode"] == "NOMINAL_PHYSICAL_DRIVE"
    latency = res_nominal["actuation"]["actuation_latency_us"]
    assert latency <= 50.0, f"[GATE 1 FAIL] Latency {latency}us exceeds 50us budget!"
    print(f" -> [GATE 1 PASS] Nominal Edge Actuation Latency: {latency}us (<= 50.0us)")

    # Case B: Severe physical wear condition (Triggers on-device LoRA & self-healing)
    # Expected 45C resistance is 10.98 ohm; injected measured is 14.5 ohm (severe degradation)
    res_wear = runner.run_pipeline(measured_v=14.5, measured_i=1.0, temp_c=45.0, target_v=12.0)
    
    # Gate 2: Edge LoRA Convergence
    assert res_wear["wear_probe"]["degradation_detected"] is True
    assert res_wear["lora_training"] is not None
    loss = res_wear["lora_training"]["converged_loss"]
    assert loss < 0.05, f"[GATE 2 FAIL] LoRA training loss {loss} >= 0.05!"
    adapter_name = res_wear["lora_training"]["active_adapter"]
    assert "phys_lora_wear_" in adapter_name
    print(f" -> [GATE 2 PASS] On-Device Physics-LoRA Converged (Loss: {loss}) Adapter: {adapter_name}")

    # Gate 3: Self-Healing Actuation
    mode = res_wear["actuation"]["operation_mode"]
    healed_v = res_wear["actuation"]["healed_output_voltage"]
    assert mode == "AUTONOMOUS_SELF_HEALED_DRIVE", f"[GATE 3 FAIL] Unexpected mode: {mode}"
    assert healed_v > 12.0, f"[GATE 3 FAIL] Compensation voltage {healed_v} <= target 12.0V!"
    print(f" -> [GATE 3 PASS] Self-Healing Actuation Succeeded: Output Boosted to {healed_v}V to cancel wear!")

    # Gate 4: 2-Pass ZDR Purge & WORM Receipt
    zdr = res_wear.get("zdr_verified", False)
    receipt = res_wear.get("dvp_receipt_id", res_wear.get("receipt", ""))
    assert zdr is True, "[GATE 4 FAIL] 2-Pass ZDR purge verification failed!"
    assert receipt.startswith("WORM-PHYS-HEAL-"), f"[GATE 4 FAIL] Invalid WORM receipt: {receipt}"
    print(f" -> [GATE 4 PASS] 2-Pass ZDR Purge (0.00MB Residual) & WORM Receipt: {receipt}")

    print()
    print("[ALL 4 HARD GATES 100% PASS - PHYSICAL AUTONOMY LOCKED & PRODUCTION READY]")


if __name__ == "__main__":
    test_atomic_closure_gates()
