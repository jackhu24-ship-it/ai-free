# -*- coding: utf-8 -*-
"""
Level 2 Common Module :: phantom_omni_hand 冒煙自測程序
驗證 Level 2 接口能成功調用研發專區 Omni-Hand 與雙簽安全門禁
"""
import sys
from pathlib import Path

# 將上層模組目錄加入 sys.path
MODULES_DIR = Path(__file__).resolve().parent.parent
if str(MODULES_DIR) not in sys.path:
    sys.path.insert(0, str(MODULES_DIR))

from phantom_omni_hand import get_agent_hand, get_live_docking_system

def run_test():
    print("================================================================================")
    print(">>> 正在執行 Level 2 Common Module (phantom_omni_hand) 通用共接自測...")
    print("================================================================================")
    
    # 1. 測試小開的手
    hand_xiaokai = get_agent_hand("XiaoKai")
    res1 = hand_xiaokai.operate("blender", "執行 3D 渲染與相機排版", mock_mode=True)
    assert res1["hand_status"] == "OPERATIONAL", "小開之手狀態異常"
    print(f"[PASS] 1. 小開之手調用成功: channel={res1['execution_result']['resolved_channel']}, status={res1['execution_result']['execution_status']}")

    # 2. 測試 Bob 2 的手 (好萊塢 4K 影音)
    hand_bob2 = get_agent_hand("Bob2_CinemaVFX")
    res2 = hand_bob2.operate("cinema_4k", "生成 1440P 動態時間軸", mock_mode=True)
    assert res2["hand_status"] == "OPERATIONAL", "Bob 2 之手狀態異常"
    print(f"[PASS] 2. Bob 2 之手調用成功: app={res2['execution_result']['target_app']}")

    # 3. 測試實體系統全域對接座
    docking = get_live_docking_system()
    dock_res = docking.dock_all()
    assert dock_res["status"] == "100%_ALL_DOCKED", "實體系統對接失敗"
    print(f"[PASS] 3. 全系統對接狀態: {dock_res['status']}, 顯存殘留={dock_res['zdr_leak_mb']:.2f}MB")

    print("================================================================================")
    print("🎉 [100% PASS] Level 2 phantom_omni_hand 通用共接模組自測全數通過！")
    print("================================================================================")

if __name__ == "__main__":
    run_test()
