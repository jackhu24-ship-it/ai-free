# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Step 4 End-to-End Test Task for PG-MOD-04-CRITIC
實體檔案路徑：07_驗收測試庫_Level5_Tests/test_task_04_dynamic_critic_audit.py
"""

import sys
from pathlib import Path

# 定位專案根目錄
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from importlib import import_module
runner_mod = import_module("04_功能模組庫_Level2_Modules.dynamic_critic.runner")
DynamicCriticRunner = runner_mod.DynamicCriticRunner


def run_e2e_audit():
    print("\n" + "=" * 80)
    print("🛡️  PHANToM Grid :: PG-MOD-04-CRITIC 端到端驗收測試 (Step 4 Task)")
    print("=" * 80)

    runner = DynamicCriticRunner()
    base_feat = [0.5] * 64
    valid_quat = [0.0, 0.0, 0.0, 1.0]

    # 1. 正常巡航測試
    step1 = runner.step(valid_quat, base_feat, base_feat, vram_usage_gb=41.5)
    assert step1["phase3"]["fsm_state"] == "NOMINAL", "巡航狀態異常"
    assert step1["phase4"]["zdr_residual_mb"] == 0.00, "ZDR 銷毀未清零"
    print(f"✔ [PASS] 正常巡航判定：State={step1['phase3']['fsm_state']}, Damping={step1['phase3']['damping_factor']}x")

    # 2. 注入 1.35x 剛性阻尼
    drift_feat = [0.60] * 64
    step2 = runner.step(valid_quat, drift_feat, base_feat, vram_usage_gb=43.0)
    assert step2["phase3"]["fsm_state"] == "DAMP_L1", "1.35x 阻尼未觸發"
    assert step2["phase3"]["damping_factor"] == 1.35, "阻尼係數錯誤"
    print(f"✔ [PASS] 剛性阻尼介入：State={step2['phase3']['fsm_state']}, Damping={step2['phase3']['damping_factor']}x")

    # 3. 混沌震盪連續超標 ➔ FREEZE 熔斷鎖死
    severe_feat = [0.85] * 64
    runner.step(valid_quat, severe_feat, base_feat, vram_usage_gb=44.0)
    step4 = runner.step(valid_quat, severe_feat, base_feat, vram_usage_gb=44.5)
    assert step4["phase3"]["fsm_state"] == "FREEZE", "FREEZE 熔斷未觸發"
    print(f"✔ [PASS] 熔斷阻斷測試：State={step4['phase3']['fsm_state']}, Damping={step4['phase3']['damping_factor']}x")

    # 4. 顯存哨兵硬熔斷截斷測試 (> 50.0 GB)
    trip_triggered = False
    try:
        runner.step(valid_quat, base_feat, base_feat, vram_usage_gb=52.4)
    except MemoryError:
        trip_triggered = True
    assert trip_triggered, "50GB 顯存硬熔斷未攔截"
    print("✔ [PASS] 顯存哨兵防禦：52.4 GB 請求已被硬性熔斷拋出 MemoryError")

    # 5. SHA-256 審計收執真確性
    receipt = step4["phase4"]["audit_receipt"]
    assert len(receipt) == 64, "SHA-256 收執長度異常"
    print(f"✔ [PASS] 審計收執印記：{receipt[:16]}...{receipt[-8:]}")

    print("=" * 80)
    print("👑 [ 100% AUDIT PASS ] PG-MOD-04-CRITIC 端到端驗收全線閉環通過！")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    run_e2e_audit()