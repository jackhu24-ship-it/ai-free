# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: ARIA TITAN (Level 1 智慧型配件層)
模組: titan_adaptive_menu_engine.py
職責: 統帥動態自適應單元選單 (Dynamic Unit-Driven Parameter Nexus)
核心邏輯：
  1. 統帥只有「挑選功能單元」的手動裁量權：
     - 選單元 [1] 戰隊主權防衛 ➔ 畫面只動態展開「防衛與金庫專屬參數」
     - 選單元 [2] 商業股票量化 ➔ 畫面只動態展開「股票動能與深度流參數」
     - 選單元 [3] 商業基金配置 ➔ 畫面只動態展開「ETF效率前緣與夏普參數」
  2. 統帥選完按下「切換自動」：
     ➔ 參數自動打包精準配發給對應的 Agent
     ➔ 4 大特化 Agent 100% 自行閉環運行，統帥完全不用盯盤！
"""

import os
import sys
import json
import time
from typing import Dict, Any, List

class AdaptiveUnitMenuEngine:
    def __init__(self, config_file: str = "titan_adaptive_config.json"):
        self.config_file = config_file
        # 內建三大功能單元之「專屬參數定義」
        self.units = {
            "1": {
                "id": "UNIT_DEFENSE",
                "name": "🛡️ 戰隊主權防衛與 13 庫巡檢單元 (PHANTOM DEFENSE)",
                "target_agents": ["Coding_Agent", "Ops_Agent"],
                "params": {
                    "vault_sync_interval_s": {"desc": "金庫 SHA256 雙向核驗頻率 (秒)", "val": 1.0, "type": float},
                    "ast_security_level": {"desc": "AST 語法樹防投毒等級", "val": "STRICT_ZERO_TOLERANCE", "type": str},
                    "wal_snapshot_mode": {"desc": "WAL 記憶快照落盤頻率", "val": "REALTIME_MS", "type": str},
                    "emergency_lockdown": {"desc": "異常威脅自動熔斷", "val": True, "type": bool}
                }
            },
            "2": {
                "id": "UNIT_STOCK",
                "name": "📈 商業股票高頻動能與委託簿單元 (COMMERCIAL STOCK)",
                "target_agents": ["Quant_Agent", "Coding_Agent", "Ops_Agent"],
                "params": {
                    "stock_symbol": {"desc": "交易標的代號 (例如: NVDA, TSLA, 2330)", "val": "NVDA", "type": str},
                    "breakout_window_ticks": {"desc": "高頻動能突破時間窗 (Ticks)", "val": 20, "type": int},
                    "slippage_compensation_ms": {"desc": "毫秒級滑點補償", "val": 0.42, "type": float},
                    "max_position_leverage": {"desc": "最大持倉槓桿上限", "val": 1.5, "type": float}
                }
            },
            "3": {
                "id": "UNIT_FUND",
                "name": "📊 商業基金/ETF 資產配置與效率前緣單元 (COMMERCIAL FUND)",
                "target_agents": ["Quant_Agent", "Research_Agent", "Ops_Agent"],
                "params": {
                    "fund_portfolio_pool": {"desc": "ETF/基金資產池", "val": ["0050", "SPY", "QQQ", "GLD"], "type": list},
                    "sharpe_target_min": {"desc": "夏普比率最低門檻 (Sharpe Target)", "val": 1.42, "type": float},
                    "max_drawdown_limit_pct": {"desc": "黑天鵝最大回撤硬限制 (%)", "val": -8.7, "type": float},
                    "rebalance_strategy": {"desc": "再平衡調倉機制", "val": "MONTHLY_VOLATILITY_PARITY", "type": str}
                }
            }
        }
        self.selected_unit_id = "1"
        self.auto_pilot_running = False

    def select_unit(self, unit_key: str) -> bool:
        """統帥選擇功能單元 ➔ 畫面只顯示該單元的專屬參數"""
        if unit_key in self.units:
            self.selected_unit_id = unit_key
            self.auto_pilot_running = False
            return True
        return False

    def set_param_value(self, param_name: str, new_val: Any) -> bool:
        unit = self.units[self.selected_unit_id]
        if param_name in unit["params"]:
            unit["params"][param_name]["val"] = new_val
            return True
        return False

    def trigger_auto_pilot(self) -> Dict[str, Any]:
        """
        一鍵啟動自動！
        將目前選定單元的專屬參數，全自動精準配發給對應的特化 Agent 自行運轉！
        """
        self.auto_pilot_running = True
        active_unit = self.units[self.selected_unit_id]
        
        # 提取當前參數乾貨
        clean_params = {k: v["val"] for k, v in active_unit["params"].items()}
        
        # 配發矩陣 (Dispatched to Agents)
        dispatch_packet = {
            "unit_id": active_unit["id"],
            "unit_name": active_unit["name"],
            "commander": "JACK_HU",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "agent_assignments": {}
        }

        for agent in active_unit["target_agents"]:
            dispatch_packet["agent_assignments"][agent] = {
                "status": "RUNNING_AUTONOMOUSLY",
                "assigned_parameters": clean_params,
                "execution_policy": "NO_HUMAN_INTERVENTION_REQUIRED"
            }

        return dispatch_packet

    def render_menu(self) -> str:
        """動態選單：選什麼單元，就只出現什麼參數！"""
        u = self.units[self.selected_unit_id]
        
        lines = [
            "=" * 80,
            "⭐ PHANTOM GRID :: ARIA TITAN 統帥自適應單元控制台 (ADAPTIVE NEXUS)",
            "=" * 80,
            f"【目前運作狀態】: {'🚀 4 大 AGENT 全自動自律運轉中 (AUTO-PILOT)' if self.auto_pilot_running else '🛠️ 統帥選單挑選中 (MANUAL SELECT)'}",
            f"【當前啟用單元】: {u['name']}",
            f"【分派負責單位】: {', '.join(u['target_agents'])}",
            "-" * 80,
            "📋 該單元專屬參數列表 (此單元專用，其他單元參數自動隱藏):"
        ]

        for p_key, p_meta in u["params"].items():
            lines.append(f"  • [{p_key:28s}]: {p_meta['val']} ({p_meta['desc']})")

        lines.extend([
            "-" * 80,
            "🎮 統帥操作選項:",
            "  [1] 切換至: 🛡️ 戰隊主權防衛與 13 庫巡檢單元",
            "  [2] 切換至: 📈 商業股票高頻動能與委託簿單元",
            "  [3] 切換至: 📊 商業基金/ETF 資產配置與效率前緣單元",
            "  [A] 🔥 一鍵啟動自動化 (SWITCH TO AUTO) ➔ 參數交給 Agents 自行全封閉運行",
            "=" * 80
        ])
        return "\n".join(lines)

# --- 自檢斷言 (Self-Testing Assertions) ---
if __name__ == "__main__":
    engine = AdaptiveUnitMenuEngine()
    
    # 測試 1: 預設單元 1 (防衛) ➔ 應只有防衛參數
    menu1 = engine.render_menu()
    assert "vault_sync_interval_s" in menu1
    assert "stock_symbol" not in menu1, "單元 1 絕不可跑出股票參數"
    
    # 測試 2: 統帥切換至單元 2 (股票) ➔ 參數立即自適應變形
    engine.select_unit("2")
    menu2 = engine.render_menu()
    assert "stock_symbol" in menu2
    assert "vault_sync_interval_s" not in menu2, "單元 2 絕不可跑出防衛參數"
    
    # 測試 3: 統帥修改標的為 TSLA 並啟動自動
    engine.set_param_value("stock_symbol", "TSLA")
    packet = engine.trigger_auto_pilot()
    
    assert packet["agent_assignments"]["Quant_Agent"]["assigned_parameters"]["stock_symbol"] == "TSLA"
    assert packet["agent_assignments"]["Quant_Agent"]["status"] == "RUNNING_AUTONOMOUSLY"
    assert engine.auto_pilot_running is True
    
    # 測試 4: 統帥切換至單元 3 (基金) ➔ 參數立即自適應變為 ETF 與夏普比率
    engine.select_unit("3")
    menu3 = engine.render_menu()
    assert "sharpe_target_min" in menu3
    assert "stock_symbol" not in menu3
    
    print(menu3)
    print("\n✓ titan_adaptive_menu_engine.py: 統帥單元驅動 ✕ 參數自適應 ✕ Agent 自行閉環運行 100% PASS")
