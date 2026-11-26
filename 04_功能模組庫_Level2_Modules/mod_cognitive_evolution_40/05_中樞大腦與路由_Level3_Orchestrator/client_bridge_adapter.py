# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Cognitive Evolution Module (Level 3 Orchestrator)
Client Bridge Adapter (Cross-Project & Thin Client Service Exporter)
Author: Office 1 Sapper & Little Xiaomi
Supervisor: Acting Commander Xiaomi
Reference: AGENTS.md §5.5, MCP Standard
Invariant: Low Latency IPC, Clean Decoupled Interface
"""

from typing import Dict, Any, List, Optional
import os
import sys

# 動態引用守護進程
current_dir = os.path.dirname(os.path.abspath(__file__))
daemon_file = os.path.join(current_dir, "cognitive_orchestrator_daemon.py")

class ClientBridgeAdapter:
    """
    認知服務輸出轉接座：
    1. 為全艦專區 (Aria Titan, Vehicle Interface, Typesetting Scroll) 提供 IPC 認知呼叫接口
    2. 為外部幾米小妹 (~/.gemini 薄層) 提供極簡 Python / MCP 直通轉發
    """

    def __init__(self):
        # 延遲載入或直接初始化 daemon
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location("daemon_mod", daemon_file)
            daemon_mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(daemon_mod)
            self.daemon = daemon_mod.CognitiveOrchestratorDaemon()
        except Exception:
            self.daemon = None

    def request_reasoning_eval(self, caller: str, task_goal: str, payload_code: str) -> Dict[str, Any]:
        """
        全艦各專區統一調用接口：
        caller: 'ARIA_TITAN' | 'VEHICLE_INTERFACE' | 'TYPESETTING' | 'GEMINI_SISTER'
        """
        if not self.daemon:
            return {"status": "DEGRADED", "caller": caller, "msg": "Daemon not ready"}

        res = self.daemon.dispatch_task(goal=f"[{caller}] {task_goal}", candidate_code=payload_code)
        res["caller"] = caller
        return res

    def trigger_offline_consolidation(self) -> Dict[str, Any]:
        """手動或定時觸發仿生睡眠記憶鞏固"""
        if not self.daemon:
            return {"status": "DEGRADED", "msg": "Daemon not ready"}
        return self.daemon.trigger_sleep_cycle()

    def get_cognitive_health_metrics(self) -> Dict[str, Any]:
        """獲取中樞大腦當前健康與心智指標"""
        if not self.daemon:
            return {"status": "OFFLINE"}
        return {
            "status": "ONLINE",
            "state": self.daemon.state,
            "distilled_rules_count": len(self.daemon.distilled_armor),
            "pending_traces_count": len(self.daemon.episodic_history),
            "idle_timeout_sec": self.daemon.idle_timeout_sec
        }
