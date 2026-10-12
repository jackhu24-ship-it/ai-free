# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: ARIA TITAN (Level 1 配件層)
模組: titan_unified_config.py
職責: 統帥一體化參數中樞 (Unified Parameter Nexus)
支援：
  1. 「手動配置 (Manual Config)」：一個互動選單，決定所有運作參數。
  2. 「自動執行 (Auto Pilot)」：一鍵將設定好的全域參數，精確配發至 4 大特化 Agent。
  3. WAL 快照儲存：所有選單設定即時落盤，重啟 100% 記憶還原。
"""

import os
import sys
import json
import time
from typing import Dict, Any

CONFIG_FILE = "titan_active_config.json"

class TitanUnifiedConfigNexus:
    """統帥一鍵選單參數分發中樞"""
    def __init__(self, storage_dir: str = "."):
        self.storage_path = os.path.join(storage_dir, CONFIG_FILE)
        self.config: Dict[str, Any] = self._load_or_default()

    def _load_or_default(self) -> Dict[str, Any]:
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        # 預設基準配置 (Default Golden Baseline)
        return {
            "mode": "PHANTOM_DEFENSE",         # [1] 運作模式: PHANTOM_DEFENSE / COMMERCIAL_STOCK / COMMERCIAL_FUND
            "ai_engine": "OLLAMA_LOCAL",       # [2] 推論核心: OLLAMA_LOCAL / CLOUD_HYBRID
            "target_symbol": "NVDA",           # [3] 標的代號 (股票: NVDA/TSLA, 基金: 0050/SPY/QQQ)
            "sharpe_threshold": 1.40,          # [4] 夏普比率門檻
            "max_drawdown_limit": -0.087,      # [5] 最大回撤硬限制 (-8.7%)
            "chaos_test_runs": 1500,           # [6] 混沌壓測次數
            "latency_budget_ms": 0.50,         # [7] 延遲上限預算 (ms)
            "auto_pilot": False,               # [8] 自動執行開關
            "updated_at": time.strftime("%Y-%m-%d %H:%M:%S")
        }

    def save(self) -> None:
        self.config["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump(self.config, f, ensure_ascii=False, indent=2)

    def set_manual_parameter(self, key: str, value: Any) -> bool:
        if key in self.config:
            self.config[key] = value
            self.save()
            return True
        return False

    def switch_to_auto(self) -> Dict[str, Dict[str, Any]]:
        """
        將手動設定好的所有參數，結構化「精確配給 4 大特化 Agent」
        """
        self.config["auto_pilot"] = True
        self.save()

        # 精準分發矩陣 (Agent Parameter Distribution Matrix)
        agent_payloads = {
            "Quant_Agent": {
                "target_symbol": self.config["target_symbol"],
                "sharpe_threshold": self.config["sharpe_threshold"],
                "max_drawdown_limit": self.config["max_drawdown_limit"],
                "mode": self.config["mode"],
                "vector_engine": "NumPy_Broadcast"
            },
            "Coding_Agent": {
                "ast_security": "STRICT_ZERO_TOLERANCE",
                "blocked_calls": ["eval", "exec", "os.system", "shutil.rmtree"],
                "verify_invariants": True,
                "ai_engine": self.config["ai_engine"]
            },
            "Research_Agent": {
                "target_symbol": self.config["target_symbol"],
                "data_isolation": "CLIENT_AIRGAP_VERIFIED",
                "search_depth": "INSTITUTIONAL_GRADE",
                "ai_engine": self.config["ai_engine"]
            },
            "Ops_Agent": {
                "mode": self.config["mode"],
                "chaos_runs": self.config["chaos_test_runs"],
                "latency_budget_ms": self.config["latency_budget_ms"],
                "ui_template": "TEMPLATE_02_CYBER_COMMAND_NEXUS",
                "receipt_signer": "JACK_HU"
            }
        }
        return agent_payloads

    def render_cli_menu(self) -> str:
        """渲染單一統帥配置選單 (符合模板 02 賽博 HUD 風格)"""
        c = self.config
        mode_str = {
            "PHANTOM_DEFENSE": "🛡️ 戰隊主權防衛",
            "COMMERCIAL_STOCK": "📈 商業股票高頻動能",
            "COMMERCIAL_FUND": "📊 商業基金/ETF資產配置"
        }.get(c["mode"], c["mode"])

        menu_text = f"""
================================================================================
⭐ PHANTOM GRID :: ARIA TITAN 統帥一體化參數控制中樞 (MENU NEXUS)
================================================================================
[目前狀態]: {'🚀 自動作戰中 (AUTO-PILOT)' if c['auto_pilot'] else '🛠️ 手動微調中 (MANUAL CONFIG)'}  |  更新時間: {c['updated_at']}
--------------------------------------------------------------------------------
 [1] 運作模式 (Mode)           : {mode_str} ({c['mode']})
 [2] AI 推論核心 (AI Engine)   : {c['ai_engine']} (Ollama 本地離線 ✕ 雲端切換)
 [3] 監控標的 (Target Symbol)  : {c['target_symbol']} (個股/ETF代號)
 [4] 夏普門檻 (Sharpe Target)  : >= {c['sharpe_threshold']}
 [5] 最大回撤 (Max Drawdown)   : <= {c['max_drawdown_limit']*100:.1f}%
 [6] 混沌壓測 (Chaos Runs)     : {c['chaos_test_runs']} 次
 [7] 延遲預算 (Latency Budget) : <= {c['latency_budget_ms']} ms
--------------------------------------------------------------------------------
 [A] 一鍵切換為【自動執行 (SWITCH TO AUTO)】➔ 參數全自動配發 4 大 Agent
 [Q] 保存並退出選單
================================================================================
"""
        return menu_text

# --- 自檢斷言 (Self-Testing Assertions) ---
if __name__ == "__main__":
    nexus = TitanUnifiedConfigNexus(storage_dir=".")
    
    # 測試手動參數調整
    nexus.set_manual_parameter("mode", "COMMERCIAL_STOCK")
    nexus.set_manual_parameter("target_symbol", "TSLA")
    nexus.set_manual_parameter("sharpe_threshold", 1.55)
    
    # 測試一鍵切換自動並分發至 4 大 Agent
    distributed = nexus.switch_to_auto()
    
    assert distributed["Quant_Agent"]["target_symbol"] == "TSLA", "Quant Agent 參數分發失敗"
    assert distributed["Quant_Agent"]["sharpe_threshold"] == 1.55, "Quant Sharpe 分發失敗"
    assert distributed["Coding_Agent"]["ast_security"] == "STRICT_ZERO_TOLERANCE", "Coding AST 分發失敗"
    assert distributed["Ops_Agent"]["ui_template"] == "TEMPLATE_02_CYBER_COMMAND_NEXUS", "Ops UI 模板分發失敗"
    assert nexus.config["auto_pilot"] is True, "自動模式標記失敗"
    
    print(nexus.render_cli_menu())
    print("✓ titan_unified_config.py: 單一選單參數中樞與 Agent 自動分發 100% PASS")
