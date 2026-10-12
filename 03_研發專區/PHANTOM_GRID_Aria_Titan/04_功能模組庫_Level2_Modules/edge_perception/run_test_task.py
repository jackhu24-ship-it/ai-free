"""
PHANToM Grid :: Edge Embodied Perception (PG-MOD-06-EDGE)
Step 4: 任務級黑盒驗收腳本 (run_test_task.py)
雙場景黑盒檢驗：
  Scenario A: 10 幀黃金基準連續平穩走通 (Nominal Tracking, 1.0x, ZDR 物理銷毀)
  Scenario B: 極限混沌故障注入壓測 (1.35x 動態阻尼介入、50GB 熔斷硬攔截、零崩潰)
"""

import sys
import gc
import math
import hashlib
from pathlib import Path

# 掛載模組抽屜
CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from runner import EdgePerceptionRunner, VRAMGuardException, QuaternionAnomalyException


def run_scenario_a():
    """Scenario A: 黃金基準 10 幀連續感知流動驗證"""
    print("\n[SCENARIO A] 啟動 10 幀黃金基準連續感知流動驗證...")
    runner = EdgePerceptionRunner(vram_hard_ceiling_gb=50.0)

    for frame_id in range(1, 11):
        ts = 100.0 + frame_id * 5.0
        feat = [1.0 + (frame_id * 0.01)] * 64
        quat = [0.0, 0.0, 0.0, 1.0]

        out_feat, receipt = runner.process_sensor_frame(
            timestamp_ms=ts,
            rgbd_feat=feat,
            imu_quat=quat,
            vram_simulated_gb=42.0,
            injected_e=0.04
        )

        assert len(out_feat) == 64
        assert receipt["damping_scalar"] == 1.0, f"Frame {frame_id}: Damping mismatch"
        assert receipt["zdr_verified"] is True, f"Frame {frame_id}: ZDR unverified"
        assert len(receipt["state_fingerprint"]) == 64, f"Frame {frame_id}: Audit fingerprint invalid"

        print(f"  --> Frame {frame_id:02d}/10 PASS | Damping: 1.0x | ZDR: Clean | Fingerprint: {receipt['state_fingerprint'][:12]}...")

    print("🏆 [SCENARIO A COMPLETED] 10/10 幀黃金流動全數通過，零記憶體殘留！\n")


def run_scenario_b():
    """Scenario B: 極限混沌故障注入壓測 (阻尼躍遷、幾何畸變硬熔斷)"""
    print("[SCENARIO B] 啟動極限混沌故障注入壓測 (Chaos Fault Injection)...")
    runner = EdgePerceptionRunner(vram_hard_ceiling_gb=50.0)
    feat_base = [2.0] * 64
    quat_valid = [0.0, 0.0, 0.0, 1.0]

    # 1. Chaos 1: 注入對極幾何漂移 (e = 0.12) -> 必須觸發 1.35x 剛性阻尼衰減
    print("  --> [Chaos 1] 注入幾何漂移殘差 e=0.12...")
    out_damped, r1 = runner.process_sensor_frame(
        timestamp_ms=200.0,
        rgbd_feat=feat_base,
        imu_quat=quat_valid,
        vram_simulated_gb=43.0,
        injected_e=0.12
    )
    assert r1["damping_scalar"] == 1.35, f"Chaos 1 失敗: 未觸發 1.35x 阻尼，目前為 {r1['damping_scalar']}"
    assert abs(out_damped[0] - (feat_base[0] / 1.35)) < 1e-5
    print("      ✔ 成功攔截並切換至 1.35x 剛性幾何阻尼！")

    # 2. Chaos 2: 注入畸變四元數 (||q|| 近零) -> 必須被 Ingress Gateway 0毫秒拒絕
    print("  --> [Chaos 2] 注入幾何破裂畸變四元數 [0.0, 0.0, 0.0, 0.0]...")
    corrupt_intercepted = False
    try:
        runner.process_sensor_frame(
            timestamp_ms=205.0,
            rgbd_feat=feat_base,
            imu_quat=[0.0, 0.0, 0.0, 0.0],
            vram_simulated_gb=43.0,
            injected_e=0.04
        )
    except QuaternionAnomalyException:
        corrupt_intercepted = True
        print("      ✔ Phase 1 Ingress 閘門精準拋出 QuaternionAnomalyException 攔截！")
    assert corrupt_intercepted, "Chaos 2 失敗: 畸變四元數穿透閘門！"

    # 3. Chaos 3: 注入顯存突波 (53.5 GB > 50.0 GB) -> 必須觸發硬熔斷
    print("  --> [Chaos 3] 注入顯存激增突波 53.5 GiB (> 50.0 GiB)...")
    vram_tripped = False
    try:
        runner.process_sensor_frame(
            timestamp_ms=210.0,
            rgbd_feat=feat_base,
            imu_quat=quat_valid,
            vram_simulated_gb=53.5,
            injected_e=0.04
        )
    except VRAMGuardException as e:
        vram_tripped = True
        print(f"      ✔ Phase 2 Staging 哨兵精準觸發硬熔斷: {e}")
    assert vram_tripped, "Chaos 3 失敗: 50GB 熔斷未生效！"

    print("🏆 [SCENARIO B COMPLETED] 混沌故障防禦全數命中，系統安全無虞！\n")


def main():
    print("=" * 70)
    print("👑 PHANToM GRID :: TASK-LEVEL BLACKBOX ACCEPTANCE (STEP 4)")
    print("=" * 70)

    run_scenario_a()
    run_scenario_b()

    print("=" * 70)
    print("🏆 [ ALL 4 TASKS PASSED - PRODUCTION READY ]")
    print("=" * 70)


if __name__ == "__main__":
    main()