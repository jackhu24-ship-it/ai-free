# -*- coding: utf-8 -*-
"""
👑 PHANToM GRID :: MICRO TYPOGRAPHY SHAPER SPECIFICATION CONTRACT
模組抽屜: 04_功能模組庫_Level2_Modules/micro_typography_engine/shaper_spec.py
職責: 鎖定 OpenType tnum/zero 特性、JIS X 4051 標點禁則與中西混排 0.25em 間距合約
安全標準: ASIL-D / 表一臨界矩陣定錨 / 0 外部相依 (純標準庫)
"""
import dataclasses
from typing import List, Dict, Set

# 標稱規格與臨界門檻
NOMINAL_QUARTER_EM_RATIO: float = 0.25
MAX_JITTER_RATIO: float = 0.05
DEFAULT_FONT_SIZE_PT: float = 12.0

# OpenType 剛性啟用特性
OPENTYPE_REQUIRED_FEATURES: Dict[str, int] = {
    "tnum": 1,  # Tabular Figures (等寬數字，縱向對齊)
    "zero": 1,  # Slashed Zero (帶斜線零，區隔英文字母 O)
    "kern": 1,  # Kerning (字偶距微調)
    "liga": 1,  # Standard Ligatures (標準連字)
}

# JIS X 4051 標點禁則定義
LINE_START_FORBIDDEN: Set[str] = {
    "）", "]", "｝", "、", "，", "。", "．", "！", "？", "：", "；", "”", "’", "»"
}

LINE_END_FORBIDDEN: Set[str] = {
    "（", "[", "｛", "“", "‘", "《", "〈", "«"
}

@dataclasses.dataclass(frozen=True)
class ShapedGlyph:
    """經微觀整形後之單一字形資料契約"""
    char: str
    is_cjk: bool
    advance_width: float
    x_offset: float = 0.0
    y_offset: float = 0.0

@dataclasses.dataclass
class ShapingOutput:
    """微觀整形輸出封裝"""
    raw_text: str
    shaped_glyphs: List[ShapedGlyph]
    quarter_em_spaces_inserted: int
    features_active: Dict[str, int]