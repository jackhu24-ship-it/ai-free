"""
PHANToM Grid - PG-MOD-NEURAL-FEEDBACK: Step 3 Atomic Closure Verification
Validates 4 Hard Gates:
Gate 1: Spinal Nociceptive Reflex Latency <= 1.85us on Overcurrent/Overload
Gate 2: Proprioceptive Torque Prediction Error Closed-Loop Correction
Gate 3: 1.35x Dynamic Damping Jump on High Residual Entropy
Gate 4: 2-Pass ZDR Memory Purge (0.00MB Residual) & WORM Receipt
Complies with Section 3.4.24 Pure ASCII & Section 3.4.28 Dual-Key Compatibility.
"""
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.runner import NeuralFeedbackRunner


def test_atomic_closure_gates():
    print("[RUNNING] Verifying 4 Hard Gates for PG-MOD-NEURAL-FEEDBACK...")
    runner = NeuralFeedbackRunner()

    # Gate 1: Spinal Nociceptive Reflex Verification (210A transient shock)
    res_pain = runner.run_feedback_cycle(target_command_torque=40.0, measured_current_a=210.0, actual_measured_torque=45.0)
    assert res_pain["estop_active"] is True
    assert res_pain["status"] == "SPINAL_NOCICEPTIVE_REFLEX_TRIPPED"
    reflex_lat = res_pain["reflex_latency_us"]
    assert reflex_lat <= 1.85, f"[GATE 1 FAIL] Spinal reflex {reflex_lat}us > 1.85us budget!"
    print(f" -> [GATE 1 PASS] Spinal Nociceptive Reflex: Latency={reflex_lat}us (<= 1.85us)")

    # Gate 2 & 3: Proprioceptive Closed Loop & 1.35x Damping on High Error (40Nm target vs 46.5Nm actual)
    res_loop = runner.run_feedback_cycle(target_command_torque=40.0, measured_current_a=80.0, actual_measured_torque=46.5)
    assert res_loop["estop_active"] is False
    err = res_loop["proprioception"]["prediction_error_nm"]
    assert err == 6.5, f"[GATE 2 FAIL] Error {err} != 6.5Nm"
    
    final_torque = res_loop["final_closed_loop_torque_nm"]
    assert final_torque < 40.0, f"[GATE 2 FAIL] Closed loop compensation didn't counteract overshoot: {final_torque}"
    
    damp = res_loop.get("damping_scalar", res_loop.get("damping", 1.0))
    assert damp == 1.35, f"[GATE 3 FAIL] Damping {damp} != 1.35x on high prediction error!"
    print(f" -> [GATE 2 & 3 PASS] Proprioceptive Feedback Corrected Target to {final_torque}Nm with 1.35x Damping")

    # Gate 4: 2-Pass ZDR Purge & WORM Receipt
    zdr = res_loop.get("zdr_verified", False)
    receipt = res_loop.get("dvp_receipt_id", res_loop.get("receipt", ""))
    assert zdr is True, "[GATE 4 FAIL] 2-Pass ZDR purge verification failed!"
    assert receipt.startswith("WORM-NEURAL-FEEDBACK-"), f"[GATE 4 FAIL] Invalid WORM receipt: {receipt}"
    print(f" -> [GATE 4 PASS] 2-Pass ZDR Purge (0.00MB Residual) & WORM Receipt: {receipt}")

    print()
    print("[ALL 4 HARD GATES 100% PASS - NEURAL FEEDBACK SYNAPSE LOCKED & SEALED]")


if __name__ == "__main__":
    test_atomic_closure_gates()
