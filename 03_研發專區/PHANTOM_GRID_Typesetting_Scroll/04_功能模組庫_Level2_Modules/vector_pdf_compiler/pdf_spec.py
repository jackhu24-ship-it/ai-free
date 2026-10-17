# -*- coding: utf-8 -*-
"""
👑 PHANToM GRID :: VECTOR PDF COMPILER SPECIFICATION CONTRACT
模組抽屜: 04_功能模組庫_Level2_Modules/vector_pdf_compiler/pdf_spec.py
職責: 鎖定 A4/16:9 版面尺寸、§3.3 垂直內容覆蓋率 (>=78.0%) 與出版級色彩契約
安全標準: ASIL-D / 表一臨界矩陣定錨 / 0 外部相依 (純標準庫)
"""
import dataclasses
from typing import Dict, Tuple

# 頁面幾何規格定錨 (點 pt 單位)
PAGE_SIZE_A4: Tuple[float, float] = (595.27, 841.89)       # 寬 210mm x 高 297mm
PAGE_SIZE_16_9: Tuple[float, float] = (960.0, 540.0)       # 橫式簡報出版

# §3.3 幾何天規常數
MIN_VERTICAL_COVERAGE: float = 0.780    # 垂直內容覆蓋率門檻 >= 78.0%
SAFE_MARGIN_X_PT: float = 42.5          # 15.0 mm 左右邊界留白
SAFE_MARGIN_Y_PT: float = 34.0          # 12.0 mm 上下邊界留白
MAX_VRAM_GB: float = 50.0               # 顯存哨兵硬上限

# 出版級色彩契約 (消除純死黑)
PALETTE_GRAPHITE_TEXT: str = "#2D3748"  # 石墨深灰正文
PALETTE_DEEP_NAVY: str = "#0B0F19"      # 科技暗藍底板
PALETTE_ACCENT_CYAN: str = "#00F0FF"    # 賽博高亮青
PALETTE_BORDER_GRAY: str = "#4A5568"    # 輔助卡片邊框

@dataclasses.dataclass(frozen=True)
class PageGeometryConfig:
    """頁面幾何與邊界合約"""
    page_width: float
    page_height: float
    margin_x: float = SAFE_MARGIN_X_PT
    margin_y: float = SAFE_MARGIN_Y_PT

    @property
    def printable_width(self) -> float:
        return self.page_width - (self.margin_x * 2)

    @property
    def printable_height(self) -> float:
        return self.page_height - (self.margin_y * 2)

@dataclasses.dataclass
class CompiledPdfResult:
    """編譯產出與幾何指標契約"""
    total_pages: int
    vertical_coverage_ratio: float
    pdf_bytes_length: int
    is_coverage_compliant: bool