# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Level 4 TUI 戰情儀表板規格軌道 (tui_dashboard_spec.py)
模組代號: PG-TITAN-TUI / PG-MOD-16-TUI
設計規範: 遵循第 15 庫【華爾街暗夜泰坦】與【賽博指揮控制台】旗艦標準
邊界定義: 垂直覆蓋率 >= 78.0%、統帥銘牌隔離安全帶、ANSI 雙緩衝無撕裂、ZDR 0.00MB 殘留
"""
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
import time

@dataclass
class TUIDashboardConfig:
    width: int = 120
    height: int = 24
    min_vertical_coverage: float = 0.78
    max_nameplate_ratio: float = 0.68
    target_fps: int = 60
    max_frame_latency_ms: float = 5.0
    vram_ceiling_gb: float = 50.0
    commander_name: str = "COMMANDER JACK HU"
    secretary_name: str = "SEC XIAOMI"

@dataclass
class TelemetrySnapshot:
    vram_gb: float = 42.0
    latency_ms: float = 0.0019
    ptp_jitter_ns: float = 35.0
    overlap_ratio: float = 88.5
    damping_factor: float = 1.0
    brain_state: str = "NOMINAL_RUNNING"
    asil_d_mode: str = "ACTIVE_GUARD"
    zdr_residual_mb: float = 0.0

@dataclass
class GeometryVerificationResult:
    total_lines: int
    vertical_coverage: float
    nameplate_safe: bool
    three_column_valid: bool
    ansi_reset_valid: bool
    passed: bool
    details: Dict[str, Any] = field(default_factory=dict)

class TUIDashboardSpec:
    """
    TUI 戰情儀表板純規格驗證類 (Spec Track)
    嚴格校驗視覺天規、幾何防破框與效能臨界邊界
    """
    def __init__(self, config: Optional[TUIDashboardConfig] = None):
        self.config = config or TUIDashboardConfig()

    def validate_geometry(self, rendered_frame: str) -> GeometryVerificationResult:
        """
        驗證終端渲染畫布幾何規格：
        1. 垂直空間覆蓋率 >= 78.0%
        2. 統帥銘牌與秘書處雙簽完整存在，無吃字折行
        3. 三欄機構量化佈局完整標頭存在
        4. 結尾包含 ANSI 色彩重設符號 (\033[0m)
        """
        lines = rendered_frame.split("\n")
        total_lines = len(lines)
        coverage = total_lines / float(self.config.height)

        nameplate_safe = (
            self.config.commander_name in rendered_frame and
            self.config.secretary_name in rendered_frame
        )

        three_col = (
            "[MODULES TOPOLOGY]" in rendered_frame and
            "[4D GEOMETRY CANVAS]" in rendered_frame and
            "[MICRO-TELEMETRY]" in rendered_frame
        )

        ansi_reset = rendered_frame.endswith("\033[0m") or "\033[0m" in lines[-1]

        passed = (
            coverage >= self.config.min_vertical_coverage and
            nameplate_safe and
            three_col and
            ansi_reset
        )

        return GeometryVerificationResult(
            total_lines=total_lines,
            vertical_coverage=coverage,
            nameplate_safe=nameplate_safe,
            three_column_valid=three_col,
            ansi_reset_valid=ansi_reset,
            passed=passed,
            details={
                "coverage_pct": coverage * 100.0,
                "required_pct": self.config.min_vertical_coverage * 100.0,
                "line_count": total_lines,
                "nominal_height": self.config.height
            }
        )

    def validate_performance(self, latencies_ms: List[float]) -> bool:
        """驗證單幀平均耗時不大於門檻 (<= 5.0ms)"""
        if not latencies_ms:
            return False
        avg_latency = sum(latencies_ms) / len(latencies_ms)
        return avg_latency <= self.config.max_frame_latency_ms
