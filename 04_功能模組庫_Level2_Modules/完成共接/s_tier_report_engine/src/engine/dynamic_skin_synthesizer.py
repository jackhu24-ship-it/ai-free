"""
PHANToM Grid - PG-MOD-32-S-REPORT-ENGINE: Dynamic Skin Synthesizer
Generates unbounded, domain-adaptive, content-first CSS visual skins.
Enforces "Bone Locked, Flesh Fluid" (骨肉解耦・動態換膚):
- Bone: Strict 10/12 pages, single slide 16:9, <= 5 nodes, 85/10/5 restraint.
- Flesh: Dynamically generated color palettes, contrast ratios, and typography stacks.
"""
from typing import Dict, Any, Optional

# Preset archetype seeds (extensible, never locked)
DOMAIN_PRESETS = {
    "biomedical": {
        "name": "冰川生醫科研 (Glacier Biomedical)",
        "bg_outer": "#E8ECEF",
        "bg_slide": "#F7FAFC",
        "ink": "#0F172A",
        "sub_ink": "#334155",
        "card_bg": "#FFFFFF",
        "accent": "#0EA5E9"  # Medical Cyan / Deep Ocean
    },
    "esg_green": {
        "name": "永續綠能基建 (Sustainable ESG)",
        "bg_outer": "#E6EDE8",
        "bg_slide": "#F4F8F5",
        "ink": "#14261C",
        "sub_ink": "#2D4A3E",
        "card_bg": "#FFFFFF",
        "accent": "#10B981"  # Emerald Green
    },
    "luxury_hermes": {
        "name": "暖橘皮革高奢 (Hermès Warm Leather)",
        "bg_outer": "#1C1917",
        "bg_slide": "#292524",
        "ink": "#FAFAF9",
        "sub_ink": "#D6D3D1",
        "card_bg": "#1C1917",
        "accent": "#F97316"  # Hermès Orange
    },
    "apple_silver": {
        "name": "蘋果極簡銀白 (Apple Minimalist Silver)",
        "bg_outer": "#E5E5E7",
        "bg_slide": "#F5F5F7",
        "ink": "#1D1D1F",
        "sub_ink": "#6E6E73",
        "card_bg": "#FFFFFF",
        "accent": "#0071E3"  # Apple Blue
    },
    "swiss_editorial": {
        "name": "瑞士極簡白 (Swiss Editorial)",
        "bg_outer": "#E5E3DD",
        "bg_slide": "#F8F7F4",
        "ink": "#111111",
        "sub_ink": "#333333",
        "card_bg": "#FFFFFF",
        "accent": "#FF4F00"
    },
    "titanium_luxury": {
        "name": "黑金高奢版 (Titanium Luxury)",
        "bg_outer": "#09090B",
        "bg_slide": "#121215",
        "ink": "#F4F4F5",
        "sub_ink": "#A1A1AA",
        "card_bg": "#18181B",
        "accent": "#D4AF37"
    },
    "cyber_obsidian": {
        "name": "賽博曜石藍 (Cyber Obsidian)",
        "bg_outer": "#050811",
        "bg_slide": "#0B1120",
        "ink": "#F8FAFC",
        "sub_ink": "#94A3B8",
        "card_bg": "#111827",
        "accent": "#00F0FF"
    },
    "bauhaus_studio": {
        "name": "包浩斯工作坊 (Bauhaus Studio)",
        "bg_outer": "#DCD9CD",
        "bg_slide": "#F4F3EE",
        "ink": "#1A1A1A",
        "sub_ink": "#4A4A4A",
        "card_bg": "#FFFFFF",
        "accent": "#E63946"
    }
}

class DynamicSkinSynthesizer:
    @classmethod
    def resolve_skin(cls, skin_input: Optional[Any] = None, topic: str = "") -> Dict[str, str]:
        """
        Dynamically synthesizes a skin palette from input or topic semantics.
        Supports:
        1. Exact skin ID from presets.
        2. Custom dictionary with explicit colors.
        3. Topic-based semantic inference (biomedical, green/ESG, luxury, auto, etc.).
        4. Fallback to global sovereign default (cyber_obsidian).
        """
        if isinstance(skin_input, dict):
            # Custom dynamic palette injected by user or LLM
            return {
                "name": skin_input.get("name", "動態自定義風格 (Dynamic Custom)"),
                "bg_outer": skin_input.get("bg_outer", "#050811"),
                "bg_slide": skin_input.get("bg_slide", "#0B1120"),
                "ink": skin_input.get("ink", "#F8FAFC"),
                "sub_ink": skin_input.get("sub_ink", "#94A3B8"),
                "card_bg": skin_input.get("card_bg", "#111827"),
                "accent": skin_input.get("accent", "#00F0FF")
            }

        if isinstance(skin_input, str):
            key = skin_input.strip().lower()
            if key in DOMAIN_PRESETS:
                return DOMAIN_PRESETS[key]
            # Keyword matching
            if any(k in key for k in ["生醫", "醫療", "新藥", "bio", "med"]):
                return DOMAIN_PRESETS["biomedical"]
            if any(k in key for k in ["esg", "綠能", "永續", "環保", "green"]):
                return DOMAIN_PRESETS["esg_green"]
            if any(k in key for k in ["愛馬仕", "暖橘", "皮革", "hermes"]):
                return DOMAIN_PRESETS["luxury_hermes"]
            if any(k in key for k in ["蘋果", "銀白", "apple", "silver"]):
                return DOMAIN_PRESETS["apple_silver"]
            if any(k in key for k in ["瑞士", "極簡", "swiss", "white"]):
                return DOMAIN_PRESETS["swiss_editorial"]
            if any(k in key for k in ["黑金", "高奢", "gold", "titanium"]):
                return DOMAIN_PRESETS["titanium_luxury"]
            if any(k in key for k in ["賽博", "曜石", "cyber", "obsidian"]):
                return DOMAIN_PRESETS["cyber_obsidian"]
            if any(k in key for k in ["包浩斯", "bauhaus"]):
                return DOMAIN_PRESETS["bauhaus_studio"]

        # Topic-based semantic auto-inference
        t = topic.lower()
        if any(w in t for w in ["生醫", "醫學", "疫苗", "新藥", "健康", "biotech", "pharma"]):
            return DOMAIN_PRESETS["biomedical"]
        if any(w in t for w in ["綠能", "碳", "永續", "再生能源", "太陽能", "esg", "clean"]):
            return DOMAIN_PRESETS["esg_green"]
        if any(w in t for w in ["高奢", "精品", "珠寶", "私人銀行", "奢華", "luxury"]):
            return DOMAIN_PRESETS["luxury_hermes"]
        if any(w in t for w in ["基金", "投資", "金融", "私募", "vc", "pe", "fund"]):
            return DOMAIN_PRESETS["swiss_editorial"]
        if any(w in t for w in ["硬體", "工業", "無人機", "晶片", "車載", "cad", "cam"]):
            return DOMAIN_PRESETS["titanium_luxury"]

        # Default sovereign skin
        return DOMAIN_PRESETS["cyber_obsidian"]
