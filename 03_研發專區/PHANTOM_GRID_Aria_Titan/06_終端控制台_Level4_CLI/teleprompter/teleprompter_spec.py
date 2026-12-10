"""
PHANToM Grid // Spec 09: Teleprompter & Visualizer Specification Contract
Module: PG-MOD-09-TELEPROMPTER
Layer: Level 4 - Terminal CLI & Visualizer
Compliance: 1440P Standard / 110px Lightning Belt / 38pt Typography / 1.35x Damping / ZDR Standard
"""

import enum
from typing import Dict, List, Optional, Any

class TeleprompterStatus(str, enum.Enum):
    STREAM_NOMINAL = "STREAM_NOMINAL"       # 標稱放行 (渲染正常, 安全帶淨空, Damping 1.0x)
    DAMPED_WARNING = "DAMPED_WARNING"       # 邊界逼近 (安全帶邊緣, 注入 1.35x 剛性平滑阻尼)
    CIRCUIT_BREAKER = "CIRCUIT_BREAKER"     # 侵入避雷安全帶 (< 110px) 或溢位，硬熔斷中斷
    VRAM_OVERFLOW = "VRAM_OVERFLOW"         # 顯存超過 50GB 熔斷

class TextCardContract:
    """提詞字幕排版合約"""
    def __init__(self, card_id: str, text: str, font_size_pt: int, 
                 bottom_margin_px: int, vram_gb: float, stream_fps: float = 60.0):
        if bottom_margin_px < 110: # 110px 避雷安全帶硬熔斷
            raise ValueError(f"Bottom margin {bottom_margin_px}px violates 110px safety belt!")
        if vram_gb > 50.0:
            raise ValueError(f"VRAM allocation {vram_gb}GB exceeds 50GB hard ceiling!")

        self.card_id = card_id
        self.text = text
        self.font_size_pt = font_size_pt
        self.bottom_margin_px = bottom_margin_px
        self.vram_gb = vram_gb
        self.stream_fps = stream_fps

    def check_typography_standard(self) -> bool:
        """查驗是否符合 38pt 大字基準"""
        return self.font_size_pt >= 38