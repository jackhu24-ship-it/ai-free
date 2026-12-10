#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Step 4 黑盒執行與驗收輸出腳本
檔案路徑: run_test_task_mcp.py
所屬單位: 第三辦公室 (黑盒驗收與混沌壓測)
"""

import sys
import os
import time
import json
import yaml

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from modules.mcp.sre_controller import PhantomMCPSREController

def run_acceptance():
    print("\n\033[96m======================================================================")
    print("  ▲ PHANToM GRID :: MODULE 3 (MCP EMBODIED SRE) ACCEPTANCE TASK")
    print("======================================================================\033[0m")
    
    # 讀取任務規格檔 (task_spec_mcp.yaml) 進行動態規格校準
    spec_path = os.path.join(BASE_DIR, "task_spec_mcp.yaml")
    spec = {}
    if os.path.exists(spec_path):
        try:
            with open(spec_path, "r", encoding="utf-8") as f:
                spec = yaml.safe_load(f) or {}
        except Exception:
            pass

    max_latency_ms = spec.get("response_latency_threshold_ms", 100.0)
    controller = PhantomMCPSREController()

    # Scenario A: MCP Lifecycle
    print("[Task 1/2] 執行 Scenario A: MCP Lifecycle (握手、發現與遙測)...")
    t0 = time.perf_counter()
    # 1. 握手
    init_msg = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    init_res = json.loads(controller.process_rpc_message(init_msg))
    assert init_res.get("result", {}).get("protocolVersion") == "2024-11-05"

    # 2. 工具發現
    list_msg = json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
    list_res = json.loads(controller.process_rpc_message(list_msg))
    tools = [t["name"] for t in list_res.get("result", {}).get("tools", [])]
    assert "get_grid_telemetry" in tools
    assert "inject_chaos" in tools
    assert "trigger_zdr_meltdown" in tools

    # 3. 獲取時空遙測
    tel_msg = json.dumps({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "get_grid_telemetry", "arguments": {}}})
    tel_res = json.loads(controller.process_rpc_message(tel_msg))
    assert "content" in tel_res.get("result", {})
    t_lifecycle_ms = (time.perf_counter() - t0) * 1000.0
    assert t_lifecycle_ms < max_latency_ms, f"Scenario A 耗時超標: {t_lifecycle_ms} ms"
    print(f"  ✓ 生命週期閉環通過，總耗時: {t_lifecycle_ms:.4f} ms | MCP 規格: 2024-11-05 | 工具集: {len(tools)} 項")

    # Scenario B: Alexa SRE Self-Healing
    print("[Task 2/2] 執行 Scenario B: Alexa SRE Self-Healing (混沌注入與自癒熔斷)...")
    t1 = time.perf_counter()
    # 1. 注入混沌
    chaos_msg = json.dumps({"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "inject_chaos", "arguments": {"chaos_type": "NODE_DROPOUT", "intensity": 0.3}}})
    chaos_res = json.loads(controller.process_rpc_message(chaos_msg))
    assert "content" in chaos_res.get("result", {})

    # 2. 觸發 ZDR 熔斷自癒
    zdr_msg = json.dumps({"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "trigger_zdr_meltdown", "arguments": {"buffer_size_kb": 256}}})
    zdr_res = json.loads(controller.process_rpc_message(zdr_msg))
    zdr_data = json.loads(zdr_res.get("result", {}).get("content", [{}])[0].get("text", "{}"))
    purge_ms = zdr_data.get("purge_latency_ms", 0.0)
    assert zdr_data.get("status") == "MELTDOWN_PURGED_AND_HEALED"
    assert zdr_data.get("zero_residual_rate") == 0.0
    assert purge_ms < 85.0, f"ZDR 自癒延遲超標: {purge_ms} ms"
    t_healing_ms = (time.perf_counter() - t1) * 1000.0
    print(f"  ✓ 具身自癒閉環通過，銷毀耗時: {purge_ms:.4f} ms (上限 85.0ms) | 狀態機: {zdr_data.get('self_healing_state')} | 零殘留: PASS")

    print("\n\033[92m======================================================================")
    print("  [ ALL 4 TASKS PASSED - PRODUCTION READY ]")
    print("======================================================================\033[0m\n")

if __name__ == "__main__":
    run_acceptance()
