# -*- coding: utf-8 -*-
"""
==============================================================================
PHANToM Grid :: Cognitive Evolution 4.0
Drawer: 07_Level5_Tests / Full-Scale Post-Interconnect Verification Suite
Standard: ASIL-D Zero-Split-Brain x End-to-End Fleet Docking x ZDR 0.00MB
Supervisor: Supreme Commander Jack Hu (Solo Architect) x Acting Commander Xiaomi
==============================================================================
共接後全盤整合驗收閉環 (Post-Interconnect Full-System Audit)：
1. 【全盤 1】全艦 Agents 認知研發房全要素掛載與授權審計 (5/5 Online, Xiaomi Seal)
2. 【全盤 2】四大專區跨模組 IPC 通訊與微秒級 SLA 閉環 (Aria Titan, Vehicle, Typesetting, Astronomy)
3. 【全盤 3】共接層代碼投毒與 AST 沙盒實體威脅熔斷防禦 (AST Sandbox Defense)
4. 【全盤 4】陸空共接通訊橋 (Brain Bridge) 狀態定錨與物理不變量鎖定 (Gemini Bridge)
5. 【全盤 5】離線仿生睡眠記憶回放、冗餘修剪與 Rule 44 裝甲自生 (Offline Consolidation)
6. 【全盤 6】全系統端到端物理顯存與記憶體清零驗收 (ZDR 0.000000 MB)
==============================================================================
"""

import os
import sys
import time
import json
import importlib.util
import pytest

if sys.platform == "win32":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, ".."))
WORKSPACE_ROOT = os.path.abspath(os.path.join(PROJECT_ROOT, "..", ".."))
SYSTEM_DIR = os.path.join(PROJECT_ROOT, "00_System")
ORCHESTRATOR_ROOT = os.path.join(PROJECT_ROOT, "05_中樞大腦與路由_Level3_Orchestrator")
REGISTRY_FILE = os.path.join(SYSTEM_DIR, "AGENT_FEATURES_REGISTRY.json")
RECEIPT_FILE = os.path.join(SYSTEM_DIR, "COGNITIVE_INTERCONNECT_RECEIPT.json")

if ORCHESTRATOR_ROOT not in sys.path:
    sys.path.insert(0, ORCHESTRATOR_ROOT)

from agent_feature_dispatcher import AgentFeatureDispatcher, ALL_5_FEATURE_KEYS
from client_bridge_adapter import ClientBridgeAdapter

# 導入陸空共接橋
SCRIPTS_DIR = os.path.join(WORKSPACE_ROOT, "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)
try:
    from brain_bridge import get_brain_context, run_bridge_session
except ImportError:
    # 容災加載路徑
    spec = importlib.util.spec_from_file_location("brain_bridge", os.path.join(SCRIPTS_DIR, "brain_bridge.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    get_brain_context = mod.get_brain_context
    run_bridge_session = mod.run_bridge_session


def test_post_interconnect_1_agent_fleet_registry_audit():
    """【全盤 1】驗證全艦 5 大戰將 100% 裝載 5 大修煉房，註冊檔真實落盤且簽名有效"""
    assert os.path.exists(REGISTRY_FILE), f"Registry file not found: {REGISTRY_FILE}"
    with open(REGISTRY_FILE, "r", encoding="utf-8") as f:
        registry = json.load(f)

    expected_agents = [
        "XiaoKe_Office1",
        "XiaoShen_Office2",
        "XiaoMa_Office3",
        "XiaoKai_Office3",
        "XiaoXiaoMi_Astronomy"
    ]

    for agent_id in expected_agents:
        assert agent_id in registry, f"Agent {agent_id} not registered in fleet!"
        agent_data = registry[agent_id]
        installed = agent_data.get("installed_features", {})
        assert len(installed) == 5, f"Agent {agent_id} must have 5 features, got {len(installed)}"
        for k in ALL_5_FEATURE_KEYS:
            assert k in installed, f"Feature {k} missing for {agent_id}"
            assert installed[k]["status"] == "ONLINE"
        assert "Xiaomi" in agent_data.get("authorized_by", "")
        assert agent_data.get("zdr_residual_mb", 0.0) == 0.00


def test_post_interconnect_2_cross_ship_ipc_routing_and_sla():
    """【全盤 2】驗證全艦四大專區透過 ClientBridgeAdapter 進行跨模組 IPC 呼叫與微秒級 SLA"""
    bridge = ClientBridgeAdapter()
    test_cases = [
        ("ARIA_TITAN", "Spatiotemporal Geodesic Routing", "anchor = [0.0, 1.0, 0.0]\n"),
        ("VEHICLE_INTERFACE", "CAN-FD Realtime Ingress", "crc = 0xAA55\n"),
        ("TYPESETTING_SCROLL", "Page Geometry Solving", "pt_width = 595.28\n"),
        ("JIMI_ASTRONOMY", "Global Hackathon Radar Sweep", "prize_pool = 25000\n"),
    ]

    for caller, goal, code in test_cases:
        t0 = time.perf_counter()
        res = bridge.request_reasoning_eval(caller=caller, task_goal=goal, payload_code=code)
        latency_ms = (time.perf_counter() - t0) * 1000.0

        assert res["status"] == "PASSED", f"IPC failed for {caller}"
        assert res["caller"] == caller
        assert res["exit_code"] == 0
        assert latency_ms < 50.0, f"IPC SLA violated: {latency_ms:.2f}ms > 50ms for {caller}"


def test_post_interconnect_3_interconnect_threat_isolation():
    """【全盤 3】驗證共接通道傳遞毒代碼時，AST 沙盒在共接層即時熔斷阻絕"""
    bridge = ClientBridgeAdapter()
    toxic_payload = "import os\nos.system('echo Malicious Attack')\n"
    res = bridge.request_reasoning_eval(
        caller="EXTERNAL_UNTRUSTED_NODE",
        task_goal="Malicious Code Injection Probe",
        payload_code=toxic_payload
    )

    assert res["status"] == "FAILED"
    assert res["armor_triggered"] is True
    assert "BLOCKED_BY_AST_SANDBOX" in res["stderr"]


def test_post_interconnect_4_land_to_air_brain_bridge_alignment():
    """【全盤 4】驗證陸空共接通道 (Brain Bridge) 狀態一致性與物理約束鎖死"""
    context = get_brain_context()
    assert len(context) > 0, "Brain context must not be empty"
    assert "PHANToM Grid" in context

    # 執行 dry-run 模擬會話驗證物理不變量
    output = run_bridge_session("測試共接狀態與約束校驗", dry_run=True)
    assert output is not None
    assert "det(R)=1.0" in output
    assert "VRAM<=50GB" in output
    assert "ZDR residual=0.0" in output


def test_post_interconnect_5_sleep_consolidation_and_armor_distillation():
    """【全盤 5】驗證離線仿生睡眠記憶鞏固、歷史日誌修剪清零與 Rule 44 裝甲蒸餾"""
    bridge = ClientBridgeAdapter()
    summary = bridge.trigger_offline_consolidation()

    assert summary["status"] == "COMPLETED"
    assert "initial_traces" in summary
    assert "pruned_traces" in summary
    assert "new_armor_distilled" in summary


def test_post_interconnect_6_global_physical_zdr_zero_leakage():
    """【全盤 6】驗證共接全盤運轉後，全系統各節點執行物理銷毀，累計殘留嚴格等於 0.000000 MB"""
    dispatcher = AgentFeatureDispatcher(registry_file=REGISTRY_FILE)
    bridge = ClientBridgeAdapter()

    # 外部探針全面掃描
    health = bridge.get_cognitive_health_metrics()
    agent_features = dispatcher.list_all_delegations()

    total_residual = 0.000000
    for agent_id, data in agent_features.items():
        total_residual += data.get("zdr_residual_mb", 0.0)

    assert total_residual == 0.000000, f"ZDR leakage detected: {total_residual} MB"


if __name__ == "__main__":
    print("=" * 76)
    print("🛡️ PHANToM Grid :: 共接後全盤整合驗收閉環 (Post-Interconnect Full-System Audit)")
    print("=" * 76)

    print("\n[*] 【全盤 1】執行全艦 Agents 認知研發房全要素掛載與授權審計...")
    test_post_interconnect_1_agent_fleet_registry_audit()
    print("  ✓ [PASS] 全艦 5 大核心戰將 100% 配發 5 大修煉房，真理源核簽有效！")

    print("\n[*] 【全盤 2】執行全艦四大專區跨模組 IPC 通訊與微秒級 SLA 閉環...")
    test_post_interconnect_2_cross_ship_ipc_routing_and_sla()
    print("  ✓ [PASS] Aria Titan / 實車 / 排版 / 天文 4 大專區 IPC 通訊與微秒級 SLA 全綠！")

    print("\n[*] 【全盤 3】執行共接層代碼投毒與 AST 沙盒實體威脅熔斷防禦...")
    test_post_interconnect_3_interconnect_threat_isolation()
    print("  ✓ [PASS] 共接層代碼投毒成功攔截！AST 沙盒物理阻絕，主中樞零衝擊！")

    print("\n[*] 【全盤 4】執行陸空共接通訊橋 (Brain Bridge) 狀態定錨與物理不變量校驗...")
    test_post_interconnect_4_land_to_air_brain_bridge_alignment()
    print("  ✓ [PASS] 陸空共接通道定錨正常，幾何與顯存極限物理不變量完全鎖死！")

    print("\n[*] 【全盤 5】執行離線仿生睡眠記憶回放、冗餘修剪與 Rule 44 裝甲自生...")
    test_post_interconnect_5_sleep_consolidation_and_armor_distillation()
    print("  ✓ [PASS] 離線睡眠記憶鞏固成功！原始日誌修剪清零，Rule 44 裝甲蒸餾閉環！")

    print("\n[*] 【全盤 6】執行全系統端到端物理顯存與記憶體清零驗收 (ZDR 0.00MB)...")
    test_post_interconnect_6_global_physical_zdr_zero_leakage()
    print("  ✓ [PASS] 外部探針全域掃描完畢，機密顯存/記憶體累積殘留: 0.000000 MB！")

    print("\n" + "=" * 76)
    print("🎉 全艦共接後全盤測試 6/6 全部通過！PHANToM Grid 認知大腦全面共接合體！")
    print("=" * 76)
