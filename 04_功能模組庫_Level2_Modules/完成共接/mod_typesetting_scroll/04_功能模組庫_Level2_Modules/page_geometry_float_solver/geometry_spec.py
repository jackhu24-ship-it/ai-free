# -*- coding: utf-8 -*-
"""
👑 PHANToM GRID :: PAGE GEOMETRY FLOAT SOLVER SPECIFICATION CONTRACT
模組抽屜: 04_功能模組庫_Level2_Modules/page_geometry_float_solver/geometry_spec.py
職責: 鎖定頁面幾何尺寸、垂直基線網格步長 (14pt)、覆蓋率合約 (>= 78.0%) 與孤行寡行抑制約束
安全標準: ASIL-D / 表一臨界矩陣定錨 / 0 外部相依 (純標準庫)
"""
import dataclasses
from typing import List, Dict, Any, Optional

# A4 標稱尺寸 (72 pt / inch)
A4_WIDTH_PT: float = 595.27
A4_HEIGHT_PT: float = 841.89

# 預設頁邊距 (Top, Bottom, Left, Right)
MARGIN_TOP_PT: float = 54.0
MARGIN_BOTTOM_PT: float = 54.0
MARGIN_LEFT_PT: float = 54.0
MARGIN_RIGHT_PT: float = 54.0

# 版芯可用區域
BODY_WIDTH_PT: float = A4_WIDTH_PT - MARGIN_LEFT_PT - MARGIN_RIGHT_PT     # 487.27 pt
BODY_HEIGHT_PT: float = A4_HEIGHT_PT - MARGIN_TOP_PT - MARGIN_BOTTOM_PT   # 733.89 pt

# 表一臨界常數
BASELINE_GRID_STEP_PT: float = 14.0
MIN_COVERAGE_RATIO: float = 0.78  # 垂直覆蓋率最低門檻 78.0%
MIN_CONTINUOUS_LINES: int = 2     # 孤行寡行抑制門檻 (>= 2 行)
GLOBAL_VRAM_LIMIT_GB: float = 50.0

@dataclasses.dataclass(frozen=True)
class LayoutLine:
    """單行排版輸入"""
    line_index: int
    text: str
    height: float = 14.0
    is_paragraph_start: bool = False
    is_paragraph_end: bool = False

@dataclasses.dataclass(frozen=True)
class FloatBlock:
    """浮動元素 (圖片、圖表、銘牌保留區)"""
    block_id: str
    width: float
    height: float
    align: str = "TOP"  # TOP, BOTTOM, INLINE

@dataclasses.dataclass
class PageBlock:
    """排版完成之單頁內容"""
    page_number: int
    lines: List[Dict[str, Any]]
    floats: List[Dict[str, Any]]
    content_height: float
    coverage_ratio: float
    is_coverage_pass: bool
