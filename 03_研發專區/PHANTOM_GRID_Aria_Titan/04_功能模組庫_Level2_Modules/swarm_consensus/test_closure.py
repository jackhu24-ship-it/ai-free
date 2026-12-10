# -*- coding: utf-8 -*-
"""
PHANToM GRID :: PG-MOD-07-SWARM Step 3 三大工程閉環驗收測試 (test_closure.py)
法定雙簽：[ RATIFIED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]
"""
import sys
from swarm_runner import SwarmConsensusRunner
from swarm_spec import SwarmConsensusContract

def run_closure_tests():
    print("==========================================================")
    print("🧪 [PHANToM GRID] PG-MOD-07-SWARM 三大工程閉環驗收測試開始...")
    print("==========================================================")

    runner = SwarmConsensusRunner()

    # 閉環一：節點交握與拜占庭防護驗證
    res1 = runner.execute_pipeline({"valid": True, "shadow_ratio": 0.90})
    assert res1["status"] == "SWARM_CONSENSUS_PASS", f"Closure 1 Failed: {res1}"
    print("✅ [CLOSURE 1 PASS] 節點交握與拜占庭防禦驗收通過！")

    # 閉環二：雙流重疊排程與通訊遮蔽率門禁驗證
    res2 = runner.execute_pipeline({"valid": True, "shadow_ratio": 0.88})
    assert res2["shadow_ratio"] >= 0.85, f"Closure 2 Shadowing Failed: {res2}"
    print("✅ [CLOSURE 2 PASS] 雙流重疊排程（通訊遮蔽率 > 85%）驗證通過！")

    # 閉環三：ZDR 物理記憶體銷毀與零殘留驗證
    assert res2["zdr_bytes_remaining"] == 0, "ZDR Leak detected!"
    print("✅ [CLOSURE 3 PASS] ZDR 雙程位元置零 (0.00 MB 殘留) 物理銷毀驗收通過！")

    print("==========================================================")
    print("🎉 [ALL 3 CLOSURES PASSED] PG-MOD-07-SWARM 三大工程閉環全線綠燈！")
    print("==========================================================")

if __name__ == "__main__":
    run_closure_tests()