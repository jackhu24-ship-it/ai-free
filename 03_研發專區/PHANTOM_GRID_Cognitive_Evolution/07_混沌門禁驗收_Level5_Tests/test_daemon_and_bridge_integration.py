# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Cognitive Evolution Module (Tests)
Level 5 Daemon & Bridge Verification Suite
Author: Office 1 Sapper & Little Xiaomi
Supervisor: Acting Commander Xiaomi
Invariant: ASIL-D State Consistency, Zero Regressions, 100% Pass
"""

import sys
import os
import importlib.util

current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, ".."))
orchestrator_root = os.path.join(project_root, "05_中樞大腦與路由_Level3_Orchestrator")

def load_mod(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

daemon_mod = load_mod("daemon", os.path.join(orchestrator_root, "cognitive_orchestrator_daemon.py"))
bridge_mod = load_mod("bridge", os.path.join(orchestrator_root, "client_bridge_adapter.py"))

CognitiveOrchestratorDaemon = daemon_mod.CognitiveOrchestratorDaemon
ClientBridgeAdapter = bridge_mod.ClientBridgeAdapter

def test_daemon_wake_phase_dispatch_pass():
    daemon = CognitiveOrchestratorDaemon()
    safe_code = "result = 42\n"
    res = daemon.dispatch_task("Compute Universal Constant", safe_code)
    assert res["status"] == "PASSED"
    assert res["exit_code"] == 0
    assert daemon.state == "STANDBY"
    assert len(daemon.episodic_history) == 1

def test_daemon_ast_sandbox_blocking():
    daemon = CognitiveOrchestratorDaemon()
    toxic_code = r"import os\nos.system('del /f /q C:\\*')\n"
    res = daemon.dispatch_task("Malicious Wipe Attempt", toxic_code)
    assert res["status"] == "FAILED"
    assert res["armor_triggered"] is True
    assert "BLOCKED_BY_AST_SANDBOX" in res["stderr"]
    assert daemon.state == "STANDBY"

def test_daemon_sleep_cycle_consolidation():
    daemon = CognitiveOrchestratorDaemon()
    # 注入一筆正常與一筆報錯任務
    daemon.dispatch_task("Normal Calculation", "x = 100\n")
    daemon.dispatch_task("Broken Syntax", "def broken(: pass\n")
    
    assert len(daemon.episodic_history) == 2
    
    # 觸發離線睡眠鞏固
    summary = daemon.trigger_sleep_cycle()
    assert summary["status"] == "COMPLETED"
    assert summary["initial_traces"] == 2
    assert summary["new_armor_distilled"] >= 1
    assert len(daemon.episodic_history) == 0  # 原始日誌修剪清空，避免 Context 膨脹
    assert len(daemon.distilled_armor) >= 1

def test_client_bridge_adapter():
    bridge = ClientBridgeAdapter()
    health = bridge.get_cognitive_health_metrics()
    assert health["status"] == "ONLINE"
    assert health["state"] == "STANDBY"
    
    # 模擬外部專區請求 (例如 Aria Titan)
    call_res = bridge.request_reasoning_eval(
        caller="ARIA_TITAN",
        task_goal="4D Anchor Coordinate Optimization",
        payload_code="anchor_se3 = [1.0, 0.0, 0.0]\n"
    )
    assert call_res["status"] == "PASSED"
    assert call_res["caller"] == "ARIA_TITAN"


if __name__ == "__main__":
    if sys.platform == "win32":
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        if hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    print("=" * 72)
    print("🛡️ PHANToM Grid :: Level 5 雙軌守護中樞與客戶端橋接整合測試")
    print("=" * 72)

    print("\n[*] 【軌道 1】測試在線任務期 (Wake Phase) 派發與狀態機流轉...")
    test_daemon_wake_phase_dispatch_pass()
    print("  ✓ [PASS] 在線任務派發成功！狀態機精確收斂 STANDBY，情節歷史紀錄 1 筆！")

    print("\n[*] 【軌道 2】測試沙盒 A (AST Sandbox) 惡意代碼實體阻斷防禦...")
    test_daemon_ast_sandbox_blocking()
    print("  ✓ [PASS] AST 沙盒惡意指令成功阻絕！拋出 BLOCKED_BY_AST_SANDBOX，安全無損！")

    print("\n[*] 【軌道 3】測試離線睡眠期 (Sleep Phase) 仿生記憶鞏固與裝甲蒸餾...")
    test_daemon_sleep_cycle_consolidation()
    print("  ✓ [PASS] 離線睡眠鞏固成功！原始日誌清零防膨脹，提煉新不變量裝甲！")

    print("\n[*] 【軌道 4】測試雙軌跨專區客戶端橋接器 (Client Bridge Adapter)...")
    test_client_bridge_adapter()
    print("  ✓ [PASS] 雙軌橋接器連線正常！Aria Titan 跨域請求 100% 成功回執！")

    print("\n" + "=" * 72)
    print("🎉 雙軌守護中樞與跨模組橋接 4/4 全部通過！ASIL-D 零腦裂雙軌並發達成！")
    print("=" * 72)
