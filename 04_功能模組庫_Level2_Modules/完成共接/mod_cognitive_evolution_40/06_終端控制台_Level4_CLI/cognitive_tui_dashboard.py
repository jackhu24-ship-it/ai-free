# -*- coding: utf-8 -*-
"""
==============================================================================
PHANToM Grid :: Cognitive Evolution Module (Level 4 CLI)
Wall Street Dark Mode TUI Mind Dashboard (Interactive Edition)
Author: Office 1 Sapper & Little Xiaomi
Supervisor: Supreme Commander Jack Hu (Solo Architect) x Acting Commander Xiaomi
Reference: SPEC_16_Terminal_TUI_Dashboard.md, §3.3 Geometric Invariants
Invariant: 180px Bounds, ANSI 24-bit TrueColor, Zero-Tearing, ZDR 0.00MB
==============================================================================
"""

import sys
import os
import time
import re
import unicodedata
from typing import Dict, Any, Optional

def get_display_width(text: str) -> int:
    """計算包含 ANSI 色碼與 CJK 全形字元之真實終端顯示寬度，幾何天條防破框"""
    clean_text = re.sub(r'\033\[[0-9;]*m', '', text)
    width = 0
    for ch in clean_text:
        if unicodedata.east_asian_width(ch) in ('F', 'W'):
            width += 2
        else:
            width += 1
    return width


class CognitiveTUIDashboard:
    """
    華爾街深色 TUI 心智大盤（雙列互動控制台版）：
    1. 第一列：主動功能按鍵列 [1]~[5], [Q]
    2. 第二列：系統動態訊息列（回執、警告、耗時與狀態反饋）
    3. 全域功能說明指針面板（各研發房職責、門禁天條與作戰用途）
    """

    RESET = "\033[0m"
    BOLD = "\033[1m"
    CYAN = "\033[38;2;0;229;255m"
    GREEN = "\033[38;2;0;255;157m"
    GOLD = "\033[38;2;255;215;0m"
    PURPLE = "\033[38;2;170;0;255m"
    RED = "\033[38;2;255;85;85m"
    DARK_BG = "\033[48;2;10;14;20m"
    CARD_BG = "\033[48;2;20;27;38m"
    GRAY = "\033[38;2;120;140;160m"
    WHITE = "\033[38;2;240;240;240m"

    def __init__(self, width: int = 94):
        self.width = width

    def _pad_line(self, content_str: str) -> str:
        """根據真實顯示寬度自動補齊右側邊框，嚴防撕裂"""
        vis_w = get_display_width(content_str)
        pad_size = max(0, self.width - 2 - vis_w)
        return f"{self.CYAN}|{self.RESET} {content_str}{' ' * pad_size}{self.CYAN}|{self.RESET}"

    def render_header(self) -> str:
        border = "=" * (self.width - 2)
        title = " [PHANToM GRID] COGNITIVE EVOLUTION 4.0 MASTER DASHBOARD "
        title_w = get_display_width(title)
        pad_left = (self.width - 2 - title_w) // 2
        pad_right = max(0, self.width - 2 - title_w - pad_left)
        
        lines = [
            f"{self.CYAN}+{border}+{self.RESET}",
            f"{self.CYAN}|{' ' * pad_left}{self.BOLD}{self.GOLD}{title}{self.RESET}{' ' * pad_right}|{self.RESET}",
            f"{self.CYAN}+{border}+{self.RESET}"
        ]
        return "\n".join(lines)

    def render_metrics_cards(self, metrics: Dict[str, Any]) -> str:
        state = metrics.get("state", "STANDBY")
        rules_cnt = metrics.get("distilled_rules_count", 0)
        pending_cnt = metrics.get("pending_traces_count", 0)
        vram_mb = metrics.get("vram_usage_mb", 0.00)
        zdr_mb = metrics.get("zdr_residual_mb", 0.00)
        
        card1 = f"STATE: {self.GREEN}{state}{self.RESET}"
        card2 = f"RULES: {self.GOLD}{rules_cnt}{self.RESET}"
        card3 = f"TRACES: {self.CYAN}{pending_cnt}{self.RESET}"
        card4 = f"VRAM: {self.WHITE}{vram_mb:.2f} MB{self.RESET}"
        card5 = f"ZDR: {self.GREEN}{zdr_mb:.2f} MB{self.RESET}"

        raw_content = f" {card1}  |  {card2}  |  {card3}  |  {card4}  |  {card5}"
        return self._pad_line(raw_content)

    def render_commander_seal(self) -> str:
        auth = "COMMANDER: JACK HU (SOLO ARCHITECT) x ACTING COMMANDER: XIAOMI"
        auth_w = get_display_width(auth)
        pad_left = (self.width - 2 - auth_w) // 2
        pad_right = max(0, self.width - 2 - auth_w - pad_left)
        return f"{self.CYAN}|{' ' * pad_left}{self.GRAY}{auth}{self.RESET}{' ' * pad_right}|{self.RESET}"

    def render_action_buttons(self) -> str:
        """【第一列功能按鍵】高亮顯眼之直覺交互按鍵"""
        b1 = f"{self.BOLD}{self.GOLD}[1]{self.RESET} 🧠 狀態巡檢"
        b2 = f"{self.BOLD}{self.GOLD}[2]{self.RESET} 🌙 睡眠鞏固"
        b3 = f"{self.BOLD}{self.GOLD}[3]{self.RESET} 🚀 全艦共接"
        b4 = f"{self.BOLD}{self.GOLD}[4]{self.RESET} 🛡️ 黑盒壓測"
        b5 = f"{self.BOLD}{self.GOLD}[5]{self.RESET} 🧹 物理清零"
        bq = f"{self.BOLD}{self.RED}[Q]{self.RESET} 🚪 門禁退出"

        row = f"{b1}  |  {b2}  |  {b3}  |  {b4}  |  {b5}  |  {bq}"
        return self._pad_line(row)

    def render_system_message(self, message: str) -> str:
        """【第二列系統動態訊息列】回報最新執行成果、警告或耗時"""
        if not message:
            message = "系統運作正常，ASIL-D 零腦裂狀態機在線守護中。隨時可按 [1~5] 執行指令。"
        
        banner = f"{self.BOLD}{self.CYAN}📢 系統訊息:{self.RESET} {self.WHITE}{message}{self.RESET}"
        return self._pad_line(banner)

    def render_feature_manual(self) -> str:
        """【整個看板所有功能說明】完整作戰手冊與天條指針"""
        divider = "-" * (self.width - 2)
        lines = [
            f"{self.CYAN}+{divider}+{self.RESET}",
            self._pad_line(f"{self.BOLD}{self.GOLD}📜 控制台六大按鍵功能指針與作戰說明：{self.RESET}"),
            self._pad_line(f" • {self.GOLD}[1] 狀態巡檢{self.RESET} : 實時調閱中樞大腦心智、顯存水位、五大戰將在線健康與情節歷史。"),
            self._pad_line(f" • {self.GOLD}[2] 睡眠鞏固{self.RESET} : 強制進入離線睡眠期，回放失敗日誌、修剪冗餘歷程，提煉 Rule 44 終生裝甲。"),
            self._pad_line(f" • {self.GOLD}[3] 全艦共接{self.RESET} : 重新驗證五大將領 5 大研發房掛載與 Aria Titan/實車/排版/天文 4 專區 IPC 路由。"),
            self._pad_line(f" • {self.GOLD}[4] 黑盒壓測{self.RESET} : 一鍵觸發 Z3 幾何、Meta V-JEPA 顯存、Lean 4 形式化海關與 AST 沙盒對抗壓測。"),
            self._pad_line(f" • {self.GOLD}[5] 物理清零{self.RESET} : 執行全系統 0xAA ➔ 0x00 物理覆寫，銷毀所有暫存快取，確保 ZDR 嚴格 0.00MB。"),
            self._pad_line(f" • {self.RED}[Q] 門禁退出{self.RESET} : 安全保存狀態真理源，完整釋放所有終端把手並優雅退出。"),
            f"{self.CYAN}+{divider}+{self.RESET}",
            self._pad_line(f"{self.GRAY}立憲天條: 顯存上限 50GB 熔斷 ✕ ZDR 物理清零 (0.00MB) ✕ Spec-First 四圖一表 ✕ 統帥終審{self.RESET}")
        ]
        return "\n".join(lines)

    def render_footer_border(self) -> str:
        border = "=" * (self.width - 2)
        return f"{self.CYAN}+{border}+{self.RESET}"

    def display(self, metrics: Dict[str, Any], message: str = "") -> str:
        border = "=" * (self.width - 2)
        output = [
            self.render_header(),
            self.render_metrics_cards(metrics),
            f"{self.CYAN}+{border}+{self.RESET}",
            self.render_commander_seal(),
            f"{self.CYAN}+{border}+{self.RESET}",
            self.render_action_buttons(),
            f"{self.CYAN}+{border}+{self.RESET}",
            self.render_system_message(message),
            self.render_feature_manual(),
            self.render_footer_border()
        ]
        return "\n".join(output)


if __name__ == "__main__":
    if sys.platform == "win32":
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    dashboard = CognitiveTUIDashboard(width=94)
    sample_metrics = {
        "state": "STANDBY",
        "distilled_rules_count": 17,
        "pending_traces_count": 0,
        "vram_usage_mb": 0.00,
        "zdr_residual_mb": 0.00
    }
    sample_msg = "全艦大腦共接完成，五大核心將領已 100% 裝載研發房能力！"
    print(dashboard.display(sample_metrics, message=sample_msg))
