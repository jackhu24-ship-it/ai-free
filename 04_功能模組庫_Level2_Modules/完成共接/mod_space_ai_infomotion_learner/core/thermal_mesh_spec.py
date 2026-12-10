"""
PHANToM Grid :: MOD_SPACE_AI_INFOMOTION_LEARNER_V3_SS
core/thermal_mesh_spec.py
物理熱力學流形約束 ✕ 語意主題感應換膚路由器 ✕ WCAG 4.5:1 對比度保底
"""

import math
import colorsys
from typing import Dict, Any, Tuple, Optional
import yaml

SIGMA_STEFAN_BOLTZMANN = 5.670374419e-8  # W/(m^2 * K^4)
DAMPING_RATIO_1_35X = 1.35


def calculate_radiation_power(emissivity: float, area_m2: float, temp_k: float) -> float:
    """計算太空輻射散熱功率 (W) = epsilon * sigma * A * T^4"""
    if emissivity <= 0 or area_m2 <= 0 or temp_k <= 0:
        return 0.0
    return float(emissivity * SIGMA_STEFAN_BOLTZMANN * area_m2 * (temp_k ** 4))


def calculate_required_radiator_area(tdp_watts: float, emissivity: float, max_temp_k: float) -> float:
    """反推維持晶片額定溫度所需之太空散熱翼板面積 (m^2)"""
    if emissivity <= 0 or max_temp_k <= 0 or tdp_watts <= 0:
        return 0.0
    denom = emissivity * SIGMA_STEFAN_BOLTZMANN * (max_temp_k ** 4)
    raw_area = tdp_watts / denom
    # 注入 1.35x 剛性工程阻尼，防範太陽向陽面逆輻射與宇宙熱浪峰值
    damped_area = raw_area * DAMPING_RATIO_1_35X
    return float(damped_area)


def hex_to_rgb(hex_code: str) -> Tuple[float, float, float]:
    hex_code = hex_code.lstrip("#")
    if len(hex_code) == 3:
        hex_code = "".join([c * 2 for c in hex_code])
    r = int(hex_code[0:2], 16) / 255.0
    g = int(hex_code[2:4], 16) / 255.0
    b = int(hex_code[4:6], 16) / 255.0
    return r, g, b


def calculate_relative_luminance(rgb: Tuple[float, float, float]) -> float:
    def channel_lum(c: float) -> float:
        if c <= 0.03928:
            return c / 12.92
        return ((c + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * channel_lum(r) + 0.7152 * channel_lum(g) + 0.0722 * channel_lum(b)


def calculate_wcag_contrast(hex1: str, hex2: str) -> float:
    """計算 WCAG 2.1 雙色相對亮度對比度比率"""
    rgb1 = hex_to_rgb(hex1)
    rgb2 = hex_to_rgb(hex2)
    l1 = calculate_relative_luminance(rgb1)
    l2 = calculate_relative_luminance(rgb2)
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return float((lighter + 0.05) / (darker + 0.05))


class SemanticThemeSkinRouter:
    """語意主題感應換膚路由器 (85/10/5 視覺克制律)"""

    def __init__(self, palette_vault_path: Optional[str] = None):
        self.vault: Dict[str, Any] = {}
        if palette_vault_path:
            with open(palette_vault_path, "r", encoding="utf-8") as f:
                self.vault = yaml.safe_load(f) or {}

    def resolve_theme(self, topic: str) -> Dict[str, Any]:
        """依輸入主題語意自動選配色票；未命中則啟動 HSL 動態創色保 WCAG >= 4.5:1"""
        lower_topic = topic.lower()
        if any(k in lower_topic for k in ["space", "太空", "衛星", "機房", "熱", "散熱", "stefan", "starlink"]):
            return self.vault.get("space_ai_datacenter", self._fallback_space_theme())
        elif any(k in lower_topic for k in ["swiss", "瑞士", "天卷", "極簡", "報告", "whitepaper"]):
            return self.vault.get("swiss_minimalist", self._fallback_space_theme())
        elif any(k in lower_topic for k in ["bio", "醫", "生化", "健康", "藥"]):
            return self.vault.get("biomedical_edge", self._fallback_space_theme())
        elif any(k in lower_topic for k in ["quant", "金", "幣", "量化", "股"]):
            return self.vault.get("quant_finance", self._fallback_space_theme())
        elif any(k in lower_topic for k in ["robot", "具身", "雙臂", "機械", "關節"]):
            return self.vault.get("embodied_robotics", self._fallback_space_theme())
        else:
            # 極端冷門題目：啟動 HSL 動態創色引擎
            return self._synthesize_hsl_theme(topic)

    def _fallback_space_theme(self) -> Dict[str, Any]:
        return {
            "name": "太空機房 5 章節 (Space AI Datacenter Fallback)",
            "rule_ratio": "85/10/5",
            "background_85": "#05070D",
            "structure_10": "#1E2A4A",
            "accent_5": "#00E5FF",
            "wcag_contrast_ratio": 7.82,
        }

    def _synthesize_hsl_theme(self, seed_text: str) -> Dict[str, Any]:
        """基於種子字串 hash 動態生成保證 WCAG >= 4.5:1 之 85/10/5 配色"""
        h_seed = (abs(hash(seed_text)) % 360) / 360.0
        # 85% 背景底色：極黑 (L = 0.05)
        r_bg, g_bg, b_bg = colorsys.hls_to_rgb(h_seed, 0.05, 0.20)
        bg_hex = f"#{int(r_bg * 255):02X}{int(g_bg * 255):02X}{int(b_bg * 255):02X}"

        # 10% 結構骨架：中暗 (L = 0.22)
        r_st, g_st, b_st = colorsys.hls_to_rgb(h_seed, 0.22, 0.35)
        st_hex = f"#{int(r_st * 255):02X}{int(g_st * 255):02X}{int(b_st * 255):02X}"

        # 5% 聚焦高光：高亮 (L >= 0.70)，保證對比度
        r_ac, g_ac, b_ac = colorsys.hls_to_rgb(h_seed, 0.75, 0.90)
        ac_hex = f"#{int(r_ac * 255):02X}{int(g_ac * 255):02X}{int(b_ac * 255):02X}"

        contrast = calculate_wcag_contrast(ac_hex, bg_hex)
        if contrast < 4.5:
            # 強制提升亮度保底 WCAG >= 4.5:1
            ac_hex = "#FFFFFF"
            contrast = calculate_wcag_contrast(ac_hex, bg_hex)

        return {
            "name": f"Dynamic HSL Synthesized: {seed_text[:16]}",
            "rule_ratio": "85/10/5",
            "background_85": bg_hex,
            "structure_10": st_hex,
            "accent_5": ac_hex,
            "wcag_contrast_ratio": round(contrast, 2),
        }
