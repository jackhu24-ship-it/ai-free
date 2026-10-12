# -*- coding: utf-8 -*-
import sys
from pathlib import Path

p = Path("G:/我的雲端硬碟/260803_opencode/03_研發專區/PHANTOM_GRID_Aria_Titan/04_功能模組庫_Level2_Modules/ppm_vault")
if str(p) not in sys.path:
    sys.path.insert(0, str(p))

from runner import (
    PPMVaultRunner,
    VaultVRAMMeltdownException,
    ReplayAttackDetectedException
)

def run_tests():
    print("=" * 70)
    print("⚡ PHANToM Grid :: PG-MOD-08-VAULT STEP 3 ATOMIC CLOSURE BENCHMARK")
    print("=" * 70)

    runner = PPMVaultRunner(vram_hard_ceiling_gb=50.0)
    base_state = [1.0] * 64

    # [TEST 1] Nominal Snapshot & Nonce Invariant (nonce = 1)
    _, r1 = runner.process_vault_snapshot(1, 100.0, base_state, 42.0, 0.04)
    assert r1['damping_scalar'] == 1.0
    print("[TEST 1] Nominal Snapshot & Nonce Invariant       : 100% PASS")

    # [TEST 2] 50GB Vault VRAM Meltdown Trip (nonce = 2 推進 last_nonce 至 2，隨後熔斷)
    tripped = False
    try:
        runner.process_vault_snapshot(2, 105.0, base_state, 51.8, 0.04)
    except VaultVRAMMeltdownException:
        tripped = True
    assert tripped
    print("[TEST 2] 50GB Vault VRAM Meltdown Trip            : 100% PASS")

    # [TEST 3] Replay Attack Block & 1.35x Damping Jump
    # 3.1 注入重放攻擊 (傳入 nonce=1 <= last_nonce=2，必須被攔截)
    replay_caught = False
    try:
        runner.process_vault_snapshot(1, 110.0, base_state, 42.0, 0.04)
    except ReplayAttackDetectedException:
        replay_caught = True
    assert replay_caught

    # 3.2 正常遞增至 nonce=3，注入 0.12 幾何殘差，觸發 1.35x 剛性阻尼
    _, r3 = runner.process_vault_snapshot(3, 115.0, base_state, 43.0, 0.12)
    assert r3['damping_scalar'] == 1.35
    print("[TEST 3] Replay Attack Block & 1.35x Damping Jump : 100% PASS")

    # [TEST 4] 95ms In-Place Rollback & ZDR Purge Seal (遞增至 nonce=4，注入 e=0.22 觸發回滾)
    _, r4 = runner.process_vault_snapshot(4, 120.0, base_state, 43.5, 0.22)
    lat = r4['recovery_latency_ms']
    assert lat <= 95.0
    assert r4['zdr_verified'] is True
    print(f"[TEST 4] 95ms Rollback & ZDR Purge Seal           : 100% PASS ({lat}ms <= 95ms)")

    print("=" * 70)
    print("🏆 [ ALL 4 ATOMIC CLOSURE TESTS PASSED - PRODUCTION READY ]")
    print("=" * 70)

if __name__ == "__main__":
    run_tests()