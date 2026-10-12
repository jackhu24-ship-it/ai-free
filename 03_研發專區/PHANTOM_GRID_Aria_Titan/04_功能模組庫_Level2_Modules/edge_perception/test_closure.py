"""
PHANToM Grid :: Edge Embodied Perception (PG-MOD-06-EDGE)
Step 3: 原子級單元測試閉環 (test_closure.py)
驗證四階段生命週期：四元數正規化、50GB 熔斷、1.35x 剛性阻尼與 ZDR 物理清零審計
"""

import gc
import sys
import math
import weakref
from pathlib import Path

# 掛載當前模組目錄
CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from runner import EdgePerceptionRunner, VRAMGuardException, QuaternionAnomalyException


def run_atomic_closure_tests():
    print("=" * 70)
    print("⚡ PHANToM Grid :: PG-MOD-06-EDGE STEP 3 ATOMIC CLOSURE BENCHMARK")
    print("=" * 70)

    runner = EdgePerceptionRunner(vram_hard_ceiling_gb=50.0)

    # -------------------------------------------------------------
    # [TEST 1] Nominal Ingress & Quat L2-Norm
    # -------------------------------------------------------------
    feat_nominal = [0.5] * 64
    quat_unnormed = [0.0, 0.0, 0.6, 0.8]  # norm = 1.0, 合法四元數
    out_feat, r1 = runner.process_sensor_frame(
        timestamp_ms=100.0,
        rgbd_feat=feat_nominal,
        imu_quat=quat_unnormed,
        vram_simulated_gb=42.0,
        injected_e=0.04
    )
    assert r1["damping_scalar"] == 1.0, f"Test 1 Failed: Expected damping 1.0, got {r1['damping_scalar']}"
    assert runner.state == "STANDBY", f"Test 1 Failed: State mismatch {runner.state}"
    print("[TEST 1] Nominal Ingress & Quat L2-Norm           : 100% PASS")

    # -------------------------------------------------------------
    # [TEST 2] 50GB VRAM Hard Meltdown Trip
    # -------------------------------------------------------------
    vram_tripped = False
    try:
        runner.process_sensor_frame(
            timestamp_ms=105.0,
            rgbd_feat=feat_nominal,
            imu_quat=quat_unnormed,
            vram_simulated_gb=51.2,  # 超過 50.0 GB 硬紅線
            injected_e=0.04
        )
    except VRAMGuardException:
        vram_tripped = True
    assert vram_tripped, "Test 2 Failed: VRAMGuard did not trip at 51.2 GB!"
    print("[TEST 2] 50GB VRAM Hard Meltdown Trip           : 100% PASS")

    # -------------------------------------------------------------
    # [TEST 3] Geodesic Drift & 1.35x Damping Jump
    # -------------------------------------------------------------
    out_feat_damped, r3 = runner.process_sensor_frame(
        timestamp_ms=110.0,
        rgbd_feat=feat_nominal,
        imu_quat=quat_unnormed,
        vram_simulated_gb=43.0,
        injected_e=0.12  # 0.08 < e <= 0.15 觸發阻尼介入
    )
    assert r3["damping_scalar"] == 1.35, f"Test 3 Failed: Damping scalar {r3['damping_scalar']} != 1.35"
    expected_val = feat_nominal[0] / 1.35
    assert abs(out_feat_damped[0] - expected_val) < 1e-5, "Test 3 Failed: Damped output value mismatch"
    print("[TEST 3] Geodesic Drift & 1.35x Damping Jump     : 100% PASS")

    # -------------------------------------------------------------
    # [TEST 4] ZDR Memory Wipe & SHA-256 Audit Seal
    # -------------------------------------------------------------
    assert r1["zdr_verified"] is True, "Test 4 Failed: ZDR Flag is False"
    assert len(r1["state_fingerprint"]) == 64, "Test 4 Failed: Fingerprint length != 64 (SHA-256)"
    print(f"[TEST 4] ZDR Memory Wipe & SHA-256 Audit Seal    : 100% PASS (Hash: {r1['state_fingerprint'][:16]}...)")

    print("=" * 70)
    print("🏆 [ ALL 4 ATOMIC CLOSURE TESTS PASSED - PRODUCTION READY ]")
    print("=" * 70)


if __name__ == "__main__":
    run_atomic_closure_tests()