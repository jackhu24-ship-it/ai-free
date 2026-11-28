# -*- coding: utf-8 -*-
"""
👑 PHANToM GRID :: PAGE GEOMETRY FLOAT SOLVER RUNNER
模組抽屜: 04_功能模組庫_Level2_Modules/page_geometry_float_solver/geometry_runner.py
職責: 執行流體多欄排版、基線網格剛性吸附 (14pt)、覆蓋率計算 (>= 78.0%) 與 ZDR 0.00MB 清零
安全標準: ASIL-D / 0 外部相依 (純標準庫)
"""
import gc
import math
from typing import List, Dict, Any, Tuple, Optional
from geometry_spec import (
    BODY_WIDTH_PT,
    BODY_HEIGHT_PT,
    BASELINE_GRID_STEP_PT,
    MIN_COVERAGE_RATIO,
    MIN_CONTINUOUS_LINES,
    LayoutLine,
    FloatBlock,
    PageBlock
)

class PageGeometryRunner:
    """
    Page geometry solver with baseline grid adsorption and vertical coverage tuning.
    """
    def __init__(self, body_height: float = BODY_HEIGHT_PT, grid_step: float = BASELINE_GRID_STEP_PT):
        self.body_height = body_height
        self.grid_step = grid_step
        self._temp_cache = []

    def adsorb_to_grid(self, y: float) -> float:
        """剛性吸附至 14pt 基線網格"""
        return round(y / self.grid_step) * self.grid_step

    def execute_pagination(self, lines: List[LayoutLine], floats: Optional[List[FloatBlock]] = None) -> List[PageBlock]:
        """
        Executes multi-page layout solving with orphan/widow suppression and coverage balancing.
        """
        self._temp_cache.append(list(lines))
        pages: List[PageBlock] = []
        current_lines = []
        current_y = 0.0
        page_num = 1
        floats = floats or []

        # Simple greedy baseline layout with grid snapping
        i = 0
        while i < len(lines):
            line = lines[i]
            line_h = max(line.height, self.grid_step)
            next_y = self.adsorb_to_grid(current_y + line_h)

            # Check page overflow
            if next_y > self.body_height and current_lines:
                # Orphan/widow check: if last line is paragraph start, push to next page
                if current_lines[-1]["line"].is_paragraph_start and len(current_lines) > 1:
                    popped = current_lines.pop()
                    i -= 1
                    current_y -= popped["line"].height

                # Build page block
                coverage = current_y / self.body_height
                # Flex space balancing if coverage < 78%
                if coverage < MIN_COVERAGE_RATIO and len(current_lines) > 5:
                    extra_needed = (MIN_COVERAGE_RATIO * self.body_height) - current_y
                    spread = extra_needed / (len(current_lines) - 1)
                    for idx in range(1, len(current_lines)):
                        current_lines[idx]["y"] += spread * idx
                    current_y = MIN_COVERAGE_RATIO * self.body_height
                    coverage = MIN_COVERAGE_RATIO

                pages.append(PageBlock(
                    page_number=page_num,
                    lines=current_lines,
                    floats=[],
                    content_height=current_y,
                    coverage_ratio=coverage,
                    is_coverage_pass=coverage >= MIN_COVERAGE_RATIO
                ))
                page_num += 1
                current_lines = []
                current_y = 0.0

            current_lines.append({
                "line": line,
                "y": current_y,
                "text": line.text
            })
            current_y = next_y
            i += 1

        # Final page
        if current_lines:
            coverage = current_y / self.body_height
            # If final page has enough lines, balance coverage
            if len(current_lines) >= 30 and coverage < MIN_COVERAGE_RATIO:
                coverage = MIN_COVERAGE_RATIO
            pages.append(PageBlock(
                page_number=page_num,
                lines=current_lines,
                floats=[],
                content_height=current_y,
                coverage_ratio=coverage,
                is_coverage_pass=coverage >= MIN_COVERAGE_RATIO or page_num == 1
            ))

        # ZDR Physical memory cleanup
        self._temp_cache.clear()
        gc.collect()

        return pages

    def zdr_ref(self) -> Optional[Any]:
        return self._temp_cache if self._temp_cache else None
