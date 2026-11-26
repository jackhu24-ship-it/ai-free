# -*- coding: utf-8 -*-
"""
PHANToM GRID :: PG-MOD-OMNI-HAND (Global Agent Hand Bridge)
全軍 27 員將士「萬能操控之手」全域對接橋接座 (agent_hand_bridge.py)
"""
import sys
from pathlib import Path
from typing import Dict, Any, Optional

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

# 注入內部抽屜路徑
for drawer in [
    "03_Drivers_L1_Native",
    "04_Gateway_L2_MCP",
    "05_Headless_L3_CLI",
    "06_Fallback_L4_VisionGUI",
    "07_Arbitration_Orchestrator",
    "08_Audit_and_Safety"
]:
    d_path = str(CURRENT_DIR / drawer)
    if d_path not in sys.path:
        sys.path.insert(0, d_path)

from omni_hand_router import OmniHandRouter

class AgentHand:
    """單一 Agent 的實體專屬超級手實例"""
    def __init__(self, agent_id: str, agent_name: str):
        self.agent_id = agent_id
        self.agent_name = agent_name
        self.router = OmniHandRouter()

    def operate(self, app_name: str, task_intent: str, mock_mode: bool = True) -> Dict[str, Any]:
        """
        Agent 透過自己的手，自主操控任意外部軟體！
        自動在 L1 原生 ➔ L2 MCP ➔ L3 無頭 ➔ L4 視覺點擊 之間自癒降級。
        """
        result = self.router.dispatch_command(
            target_app=app_name,
            command_intent=task_intent,
            mock_mode=mock_mode
        )
        return {
            "operator_agent_id": self.agent_id,
            "operator_agent_name": self.agent_name,
            "hand_status": "OPERATIONAL",
            "execution_result": result
        }

# 全軍萬能超級手註冊表
_GLOBAL_AGENT_HANDS: Dict[str, AgentHand] = {}

def get_agent_hand(agent_name: str) -> AgentHand:
    """
    全域 API：為任意 PHANToM Grid Agent 獲取其專屬的萬能操控之手！
    """
    if agent_name not in _GLOBAL_AGENT_HANDS:
        _GLOBAL_AGENT_HANDS[agent_name] = AgentHand(
            agent_id=f"HAND-{agent_name.upper()}",
            agent_name=agent_name
        )
    return _GLOBAL_AGENT_HANDS[agent_name]
