# -*- coding: utf-8 -*-
"""
PHANToM GRID Level 2 Common Module :: PG-MOD-OMNI-HAND-01 (萬能操控之手全域共接模組)
全軍通用共接標準入口
"""
import sys
from pathlib import Path

# 定位底層研發專區實體代碼庫
CORE_OMNI_DIR = Path(__file__).resolve().parent.parent.parent / "03_研發專區" / "PHANTOM_GRID_Omni_Hand"
if CORE_OMNI_DIR.exists() and str(CORE_OMNI_DIR) not in sys.path:
    sys.path.insert(0, str(CORE_OMNI_DIR))

# 自動掛載內部抽屜路徑
for drawer in [
    "03_Drivers_L1_Native",
    "04_Gateway_L2_MCP",
    "05_Headless_L3_CLI",
    "06_Fallback_L4_VisionGUI",
    "07_Arbitration_Orchestrator",
    "08_Audit_and_Safety"
]:
    d_path = str(CORE_OMNI_DIR / drawer)
    if d_path not in sys.path:
        sys.path.insert(0, d_path)

from agent_hand_bridge import get_agent_hand, AgentHand
from omni_live_docking_system import OmniLiveDockingSystem, get_live_docking_system
from omni_hand_router import OmniHandRouter

__all__ = [
    "get_agent_hand",
    "AgentHand",
    "OmniLiveDockingSystem",
    "get_live_docking_system",
    "OmniHandRouter"
]
