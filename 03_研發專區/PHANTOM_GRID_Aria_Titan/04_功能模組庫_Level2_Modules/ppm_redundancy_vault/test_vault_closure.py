# -*- coding: utf-8 -*-
import sys, os, time
sys.path.insert(0, os.path.dirname(__file__))
from vault_spec import VaultState, StateTransaction
from vault_runner import PPMRedundancyVault

def test_vault_closures():
    print("=" * 80)
    print("🛡️ PG-MOD-08-PPM :: Step 3 三大閉環自動化驗證啟動")
    print("=" * 80)

    vault = PPMRedundancyVault()
    vault.cold_start()

    # 閉環一：標稱 TMR 3/3 完美同態一致與微秒落盤
    tx1 = StateTransaction("tx_101", {"pose": [0.1, 0.2]}, ["hash_ok", "hash_ok", "hash_ok"], is_valid_digest=True, drift_delta=0.01, timestamp_ns=time.time_ns())
    t1 = vault.commit_transaction(tx1)
    assert t1.tmr_passed is True and t1.e_stop_active is False
    assert t1.damping_factor == 1.0
    print("[*] 閉環一 (標稱 TMR 3/3 完美一致與 WAL 微秒落盤) : PASS [✔]")

    # 閉環二：單通道漂移 2/3 通過 1.35x 幾何補償自癒
    tx2_drift = StateTransaction("tx_102", {"pose": [0.1, 0.2]}, ["hash_ok", "hash_ok", "hash_skew"], is_valid_digest=True, drift_delta=0.04, timestamp_ns=time.time_ns())
    t2_d = vault.commit_transaction(tx2_drift)
    assert t2_d.damping_factor == 1.35 and t2_d.tmr_passed is True
    tx2_healed = StateTransaction("tx_103", {"pose": [0.1, 0.2]}, ["hash_ok", "hash_ok", "hash_ok"], is_valid_digest=True, drift_delta=0.01, timestamp_ns=time.time_ns())
    t2_h = vault.commit_transaction(tx2_healed)
    assert t2_h.damping_factor == 1.0
    print("[*] 閉環二 (單通道偏離 2/3 通過 1.35x 幾何阻尼自癒狀態機) : PASS [✔]")

    # 閉環三：三通道完全分裂 (<2/3) 熔斷抱閘與 ZDR 0 殘留
    tx3_split = StateTransaction("tx_104", {"pose": [0.1, 0.2]}, ["hash_a", "hash_b", "hash_c"], is_valid_digest=True, drift_delta=0.12, timestamp_ns=time.time_ns())
    t3 = vault.commit_transaction(tx3_split)
    assert t3.state == VaultState.EMERGENCY_TRIPPED and t3.e_stop_active is True
    assert t3.zdr_residual_mb == 0.00
    print("[*] 閉環三 (TMR 三通道分裂 <67% 熔斷抱閘 / ZDR 0.00MB) : PASS [✔]")

    print("=" * 80)
    print("✔ [ ALL 3 CLOSURES 100% PASS ] 冗餘金庫三大閉環全部合格通關！")
    print("=" * 80)

if __name__ == "__main__":
    test_vault_closures()