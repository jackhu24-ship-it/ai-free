# -*- coding: utf-8 -*-
"""
PHANToM Grid :: PPM Redundancy Vault (PG-MOD-08-VAULT)
Step 4: 任務級黑盒驗收腳本 (run_test_task.py)
雙場景黑盒檢驗：
  Scenario A: 10 輪黃金基準連續快照封存流 (Nominal Snapshot Flow, 1.0x, ZDR 物理銷毀)
  Scenario B: 極限混沌故障注入壓測 (重放攻擊拒絕、1.35x 剛性阻尼、50GB 熔斷、95ms 原地回滾)
"""

import sys
import gc
import math
import hashlib
from pathlib import Path

CURRENT_DIR = Path("G:/我的雲端硬碟/260803_opencode/03_研發專區/PHANTOM_GRID_Aria_Titan/04_功能模組庫_Level2_Modules/ppm_vault")
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from runner import (
    PPMVaultRunner,
    VaultVRAMMeltdownException,
    ReplayAttackDetectedException
)


def run_scenario_a():
    """Scenario A: 黃金基準 10 輪連續狀態快照流動驗證"""
    print("\n[SCENARIO A] 啟動 10 輪黃金基準連續快照流動驗證...")
    runner = PPMVaultRunner(vram_hard_ceiling_gb=50.0)

    for step_id in range(1, 11):
        base_state = [1.0 + (step_id * 0.01)] * 64
        out_state, receipt = runner.process_vault_snapshot(
            nonce=step_id,
            ts_ms=100.0 + step_id * 10,
            vec=base_state,
            vram_gb=42.0 + (step_id * 0.2),
            inj_e=0.04
        )

        assert len(out_state) == 64
        assert receipt["damping_scalar"] == 1.0, f"Step {step_id}: Damping mismatch"
        assert receipt["zdr_verified"] is True, f"Step {step_id}: ZDR unverified"
        assert receipt["worm_receipt_id"].startswith("WORM-VAULT-"), f"Step {step_id}: WORM ID invalid"
        assert receipt["nonce"] == step_id, f"Step {step_id}: Nonce mismatch"

        print(f"  --> Step {step_id:02d}/10 PASS | Damping: 1.0x | ZDR: Clean | WORM: {receipt['worm_receipt_id'][:20]}...")

    print("🏆 [SCENARIO A COMPLETED] 10/10 輪黃金快照全數通過，狀態防篡改且零殘留！\n")


def run_scenario_b():
    """Scenario B: 極限混沌故障注入壓測 (Chaos Fault Injection)"""
    print("[SCENARIO B] 啟動極限混沌故障注入壓測 (Chaos Fault Injection)...")
    runner = PPMVaultRunner(vram_hard_ceiling_gb=50.0)
    base_state = [2.0] * 64

    # 1. 正常打入基礎錨點 (nonce = 1)
    runner.process_vault_snapshot(nonce=1, ts_ms=100.0, vec=base_state, vram_gb=42.0, inj_e=0.03)

    # 2. Chaos 1: 注入重放攻擊 (傳入過期 nonce = 1 <= last_nonce = 1)
    print("  --> [Chaos 1] 注入快照重放攻擊 (Nonce 回退/重複)...")
    replay_intercepted = False
    try:
        runner.process_vault_snapshot(nonce=1, ts_ms=110.0, vec=base_state, vram_gb=42.0, inj_e=0.03)
    except ReplayAttackDetectedException as e:
        replay_intercepted = True
        print(f"      ✔ Phase 1 Ingress 閘門精準攔截重放攻擊: {e}")
    assert replay_intercepted, "Chaos 1 失敗: 重放攻擊未被攔截！"

    # 3. Chaos 2: 注入幾何漂移 (殘差 e = 0.12) -> 必須切換至 1.35x 剛性阻尼
    print("  --> [Chaos 2] 注入幾何特徵漂移 (殘差 e=0.12)...")
    out_damped, r2 = runner.process_vault_snapshot(nonce=2, ts_ms=120.0, vec=base_state, vram_gb=43.0, inj_e=0.12)
    assert r2["damping_scalar"] == 1.35, f"Chaos 2 失敗: 未觸發 1.35x 阻尼，目前為 {r2['damping_scalar']}"
    assert abs(out_damped[0] - (base_state[0] / 1.35)) < 1e-5
    print("      ✔ 成功切換至 1.35x 剛性阻尼衰減修復！")

    # 4. Chaos 3: 注入顯存暴增突波 (VRAM: 52.5 GiB >= 50.0 GiB) -> 觸發硬熔斷
    print("  --> [Chaos 3] 注入顯存超標突波 (VRAM: 52.5 GiB >= 50.0 GiB)...")
    vram_tripped = False
    try:
        runner.process_vault_snapshot(nonce=3, ts_ms=130.0, vec=base_state, vram_gb=52.5, inj_e=0.03)
    except VaultVRAMMeltdownException as e:
        vram_tripped = True
        print(f"      ✔ Phase 2 快照顯存哨兵精準觸發全域硬熔斷: {e}")
    assert vram_tripped, "Chaos 3 失敗: 50GB 集體熔斷未生效！"

    # 5. Chaos 4: 注入嚴重殘差破裂 (e = 0.25) -> 觸發 95ms 原地回滾
    print("  --> [Chaos 4] 注入嚴重狀態破裂 (殘差 e=0.25)，檢驗原地災備回滾...")
    out_restored, r4 = runner.process_vault_snapshot(nonce=4, ts_ms=140.0, vec=base_state, vram_gb=44.0, inj_e=0.25)
    rec_lat = r4["recovery_latency_ms"]
    assert rec_lat <= 95.0, f"Chaos 4 失敗: 回滾延遲 {rec_lat}ms > 95ms"
    assert r4["damping_scalar"] == 2.0
    print(f"      ✔ 原地災備回滾成功完成！延遲: {rec_lat}ms (遠低於 95ms 上限)")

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