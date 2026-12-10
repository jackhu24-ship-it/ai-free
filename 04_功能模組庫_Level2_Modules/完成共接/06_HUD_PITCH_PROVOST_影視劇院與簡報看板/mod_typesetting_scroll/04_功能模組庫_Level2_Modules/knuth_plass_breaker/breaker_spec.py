# -*- coding: utf-8 -*-
"""
👑 PHANToM GRID :: KNUTH-PLASS LINE BREAKER SPECIFICATION CONTRACT
模組抽屜: 04_功能模組庫_Level2_Modules/knuth_plass_breaker/breaker_spec.py
職責: 鎖定 TeX Knuth-Plass 全域斷行三元組 (Box, Glue, Penalty) 與 Demerits 懲罰函數邊界
安全標準: ASIL-D / 表一臨界矩陣定錨 / 0 外部相依 (純標準庫)
"""
import dataclasses
from typing import List, Optional

# 表一臨界常數定錨
NOMINAL_LINE_WIDTH_PT: float = 520.0
CRITICAL_TOLERANCE_RATIO: float = 2.0
GLOBAL_VRAM_LIMIT_GB: float = 50.0
NOMINAL_DAMPING: float = 1.0
DAMPED_FALLBACK: float = 1.35
INFINITY_PENALTY: float = 1e9

@dataclasses.dataclass(frozen=True)
class Box:
    """不可壓縮文字方塊 (字元、單詞、行內圖片)"""
    width: float
    text: str

@dataclasses.dataclass(frozen=True)
class Glue:
    """具彈性之空格膠水 (標稱寬度, 可伸展量, 可壓縮量)"""
    width: float = 12.0
    stretch: float = 6.0
    shrink: float = 3.0

@dataclasses.dataclass(frozen=True)
class Penalty:
    """排版斷行懲罰代價 (p = -inf: 強制斷行, p = +inf: 嚴禁斷行)"""
    width: float
    penalty: float
    flagged: bool = False  # 是否為連字號斷詞

@dataclasses.dataclass
class LineBreakResult:
    """單行排版求解結果"""
    line_index: int
    words: List[str]
    adjustment_ratio: float
    badness: float
    demerits: float
    is_damped: bool