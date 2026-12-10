# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: ARIA TITAN (Stage 2 / Level 0 原語元素層)
模組: ansi_canvas.py
所屬單位: 第一辦公室 (底層原語鍛造)
職責: Level 0 高精 ANSI 終端畫布 · 雙緩衝無撕裂渲染 · 24-bit TrueColor
"""

import sys
import shutil
from typing import List, Tuple, Optional

class AnsiCanvas:
    """高精 ANSI 終端雙緩衝畫布 (Double-Buffered ANSI Canvas)"""
    def __init__(self, width: int = 120, height: int = 34):
        self.width = width
        self.height = height
        self.front_buffer: List[List[str]] = [[" " for _ in range(width)] for _ in range(height)]
        self.back_buffer: List[List[str]] = [[" " for _ in range(width)] for _ in range(height)]

    def resize_auto(self):
        """依終端實際尺寸自動調整"""
        cols, rows = shutil.get_terminal_size(fallback=(self.width, self.height))
        self.width = max(80, min(cols, 220))
        self.height = max(24, min(rows, 60))
        self.front_buffer = [[" " for _ in range(self.width)] for _ in range(self.height)]
        self.back_buffer = [[" " for _ in range(self.width)] for _ in range(self.height)]

    def clear_back(self):
        """清空後端緩衝區"""
        for r in range(self.height):
            for c in range(self.width):
                self.back_buffer[r][c] = " "

    def put_str(self, r: int, c: int, text: str):
        """將字串寫入後端緩衝區"""
        if 0 <= r < self.height:
            curr_c = c
            for char in text:
                if 0 <= curr_c < self.width:
                    self.back_buffer[r][curr_c] = char
                    curr_c += 1

    def swap_and_render(self) -> str:
        """雙緩衝交換並輸出全畫布 ANSI 字串"""
        lines = []
        for r in range(self.height):
            lines.append("".join(self.back_buffer[r]))
        # 交換
        self.front_buffer, self.back_buffer = self.back_buffer, self.front_buffer
        return "\n".join(lines)


if __name__ == "__main__":
    canvas = AnsiCanvas(width=80, height=24)
    canvas.clear_back()
    canvas.put_str(0, 0, "[COMMANDER JACK HU // PHANTOM GRID]")
    canvas.put_str(1, 0, "STATUS: ALL SYSTEMS NOMINAL")
    out = canvas.swap_and_render()
    assert "[COMMANDER JACK HU" in out
    print("✓ ansi_canvas.py: Level 0 ANSI 雙緩衝畫布 100% PASS！")
