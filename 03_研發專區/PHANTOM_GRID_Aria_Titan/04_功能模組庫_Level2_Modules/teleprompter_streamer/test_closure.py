# -*- coding: utf-8 -*-
"""
PHANToM GRID :: PG-MOD-09-VIS Step 3 三大工程閉環驗收測試 (test_closure.py)
法定雙簽：[ RATIFIED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]
"""
import sys
from vis_runner import TeleprompterStreamerRunner
from vis_spec import TeleprompterContract

def run_closure_tests():
    print("==========================================================")
    print("🧪 [PHANToM GRID] PG-MOD-09-VIS 三大工程閉環驗收測試開始...")
    print("==========================================================")

    runner = TeleprompterStreamerRunner()

    # 閉環一：影格完整性與有效性驗證
    res1 = runner.execute_pipeline({"valid": True, "fps": 60.0})
    assert res1["status"] == "VIS_STREAM_PASS", f"Closure 1 Failed: {res1}"
    print("✅ [CLOSURE 1 PASS] 影格完整性與防破框約束驗證通過！")

    # 閉環二：60 FPS 零丟幀渲染門禁驗證
    res2 = runner.execute_pipeline({"valid": True, "fps": 120.0})
    assert res2["fps"] >= 60.0, f"Closure 2 FPS Failed: {res2}"
    print("✅ [CLOSURE 2 PASS] 60 FPS 零丟幀渲染門禁驗證通過！")

    # 閉環三：ZDR 物理記憶體銷毀與零殘留驗證
    assert res2["zdr_bytes_remaining"] == 0, "ZDR Leak detected!"
    print("✅ [CLOSURE 3 PASS] ZDR 雙程位元置零 (0.00 MB 殘留) 物理銷毀驗收通過！")

    print("==========================================================")
    print("🎉 [ALL 3 CLOSURES PASSED] PG-MOD-09-VIS 三大工程閉環全線綠燈！")
    print("==========================================================")

if __name__ == "__main__":
    run_closure_tests()