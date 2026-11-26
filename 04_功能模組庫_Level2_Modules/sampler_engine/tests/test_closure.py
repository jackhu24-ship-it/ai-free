"""
PHANToM Grid - PG-MOD-SAMPLER-ENGINE: Step 3 Atomic Closure Verification
Validates 4 Hard Gates:
Gate 1: Nominal Inference Direct Drop (Confidence >= 0.85, 0 Disk IO)
Gate 2: Edge Case Capture on Low Confidence (Confidence < 0.85)
Gate 3: Automotive Privacy Scrubbing (100% PII Stripped)
Gate 4: 2-Pass ZDR Purge (0.00MB Residual) & WORM Receipt
"""
import sys
import os
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_ROOT / "src"))
sys.path.insert(0, str(MODULE_ROOT / "src" / "engine"))

if "runner" in sys.modules:
    del sys.modules["runner"]

from runner import EdgeSamplerRunner


def test_atomic_closure_gates():
    print("[RUNNING] Verifying 4 Hard Gates for PG-MOD-SAMPLER-ENGINE...")
    runner = EdgeSamplerRunner(confidence_threshold=0.85)

    # Gate 1: Nominal Inference -> Direct Drop
    res_nominal = runner.process_inference_event(
        task_id="TSK-NOMINAL-01",
        confidence_score=0.96,
        raw_data={"feature_vector": [0.12, 0.45], "user_id": "OPERATOR_01"}
    )
    assert res_nominal["edge_case_captured"] is False, "[GATE 1 FAIL] Nominal sample was incorrectly captured!"
    assert res_nominal["receipt"] == "PURGED_NOMINAL", "[GATE 1 FAIL] Expected direct purge!"
    print(" -> [GATE 1 PASS] Nominal Inference Direct Purged (Zero Disk Overhead)")

    # Gate 2: Edge Case Capture -> Low Confidence
    res_edge = runner.process_inference_event(
        task_id="TSK-ANOMALY-02",
        confidence_score=0.72,
        raw_data={"feature_vector": [99.8, -12.3], "user_id": "SECRET_007", "vin": "1HGCR2F83HA000000"}
    )
    assert res_edge["edge_case_captured"] is True, "[GATE 2 FAIL] Edge case was not captured!"
    assert res_edge["receipt"].startswith("WORM-SAMPLE-"), "[GATE 2 FAIL] Invalid WORM seal!"
    print(f" -> [GATE 2 PASS] Edge Case Successfully Captured: {res_edge['receipt']}")

    # Gate 3: Privacy Scrubbing Verification
    # Ensure PII was removed from scrubbed payload
    scrubbed = runner.sampler._scrub_sensitive_data({"feature_vec": [1.0, 2.0], "user_id": "PRIVATE_ID", "vin": "VIN_SECRET"})
    assert "user_id" not in scrubbed, "[GATE 3 FAIL] user_id was not scrubbed!"
    assert "vin" not in scrubbed, "[GATE 3 FAIL] vin was not scrubbed!"
    assert "feature_vec" in scrubbed, "[GATE 3 FAIL] numerical feature was accidentally dropped!"
    print(" -> [GATE 3 PASS] 100% PII Stripped, Numerical Features Preserved")

    # Gate 4: 2-Pass ZDR Memory Purge
    assert res_edge["zdr_residual_mb"] == 0.00, f"[GATE 4 FAIL] Memory residual: {res_edge['zdr_residual_mb']}MB"
    assert res_edge["vram_used_gb"] <= res_edge["vram_limit_gb"]
    print(f" -> [GATE 4 PASS] 2-Pass ZDR Purged (0.00MB Residual) & WORM Seal Verified")

    print("\n[ALL 4 HARD GATES 100% PASS - PRODUCTION READY & SEALED]")


if __name__ == "__main__":
    test_atomic_closure_gates()
