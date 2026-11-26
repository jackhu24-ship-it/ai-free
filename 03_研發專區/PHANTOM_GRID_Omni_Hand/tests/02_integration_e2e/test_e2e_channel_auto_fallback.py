# -*- coding: utf-8 -*-
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "07_Arbitration_Orchestrator"))
from omni_hand_router import OmniHandRouter

def test_e2e_auto_fallback():
    router = OmniHandRouter()
    
    # 測試 1: 標稱 L1 原生直連
    r1 = router.dispatch_command("maya", "cmds.sphere()", force_fail_l1=False)
    assert r1["resolved_channel"] == "L1_NATIVE_SOCKET"
    
    # 測試 2: L1 故障時自動降級至 L2 / L3
    r2 = router.dispatch_command("maya", "cmds.renderScene()", force_fail_l1=True)
    assert r2["resolved_channel"] in ["L2_MCP_GATEWAY", "L3_HEADLESS_CLI"]
    
    # 測試 3: 完全無 API 軟體降級至 L4 視覺點擊
    r3 = router.dispatch_command("LegacyApp30YearsOld", "click_save", force_fail_l1=True)
    assert r3["resolved_channel"] == "L4_VISION_FALLBACK"
