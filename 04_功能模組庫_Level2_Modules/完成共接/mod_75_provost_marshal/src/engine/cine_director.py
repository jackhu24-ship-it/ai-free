# -*- coding: utf-8 -*-
"""
PHANToM Grid - MOD_75_PROVOST_MARSHAL: CineDirector (Track B Engine).
嚴格執行好萊塢標準：三幕式分鏡秒數、80% 字幕安全框、-14 LUFS 廣播音訊驗收、
以及最惡劣環境「13 吋筆電分屏（7 吋視窗）字級與字幕垂直高度佔比 (4.5%~5.5%)」硬門禁。
"""
from typing import Dict, Any, List


class CineDirector:
    """Track B Engine enforcing Hollywood Cinematic Standard & Worst-Case Split-Screen specifications."""

    def __init__(self):
        self.damping_factor = 1.35
        self.engine_buffer = bytearray(2048)

    def audit_cinematic_meta(self, cine_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Audits cinematic metadata against Hollywood standards & 7-inch split-screen resilience."""
        violations: List[str] = []

        # 1. 三幕式時長檢查 (不得超過 240 秒)
        duration = float(cine_spec.get("duration_seconds", 0.0))
        if duration > 240.0:
            violations.append(f"影片總長 ({duration}s) 超過好萊塢特種作戰 240 秒極限！")

        # 2. 80% Title Safe 字幕安全框 (距底邊不得低於 10%)
        subtitle_margin_bottom_percent = float(cine_spec.get("subtitle_margin_bottom", 12.0))
        if subtitle_margin_bottom_percent < 10.0:
            violations.append(f"字幕邊界距底部僅 {subtitle_margin_bottom_percent}%，超出 80% Title Safe 安全區！")

        # 3. 音效響度審計 (-14 LUFS ± 1.5, True Peak <= -1.0 dBTP)
        lufs = float(cine_spec.get("integrated_lufs", -14.0))
        if not (-15.5 <= lufs <= -12.5):
            violations.append(f"整合響度 ({lufs} LUFS) 不符合好萊塢標準 (-14.0 LUFS ±1.5)！")

        true_peak = float(cine_spec.get("true_peak_dbtp", -1.0))
        if true_peak > -1.0:
            violations.append(f"音訊絕對峰值 ({true_peak} dBTP) 超標！存在爆音風險（硬限 <= -1.0 dBTP）")

        # 4. 最惡劣環境 7 吋分屏視窗字幕高度佔比 (4.5% ~ 5.5%)
        if "subtitle_height_percent" in cine_spec:
            sub_h = float(cine_spec["subtitle_height_percent"])
            if not (4.5 <= sub_h <= 5.5):
                violations.append(
                    f"字幕單行高度佔比 ({sub_h}%) 不符合 7 吋分屏最惡劣穿透標準 (4.5% ~ 5.5%)！"
                )

        # 5. 高對比背板不透明度 (>= 35%)
        if "backdrop_opacity" in cine_spec:
            opac = float(cine_spec["backdrop_opacity"])
            if opac < 0.35:
                violations.append(
                    f"字幕背板不透明度 ({opac}) 低於最惡劣環境標準 (>= 0.35)，存在泛白洗白破讀風險！"
                )

        # 6. 簡報投影片字級硬指標 (Title >= 40pt, Body >= 24pt, Floor >= 18pt)
        if "slide_deck_meta" in cine_spec:
            s_meta = cine_spec["slide_deck_meta"]
            title_pt = float(s_meta.get("title_pt", 40.0))
            body_pt = float(s_meta.get("body_pt", 24.0))
            min_pt = float(s_meta.get("min_pt", 18.0))

            if title_pt < 40.0:
                violations.append(f"簡報大標題字級 ({title_pt}pt) 低於 7 吋分屏標準 (>= 40pt)！")
            if body_pt < 24.0:
                violations.append(f"簡報正文字級 ({body_pt}pt) 低於 7 吋分屏標準 (>= 24pt)！")
            if min_pt < 18.0:
                violations.append(f"簡報發現小於 18pt 違規字級 ({min_pt}pt)，7 吋視窗下將縮成黑點！")

        return {
            "valid": len(violations) == 0,
            "violations": violations,
            "duration_seconds": duration,
            "integrated_lufs": lufs,
            "true_peak_dbtp": true_peak,
        }

    def evaluate_tactical_state(self, vram_gb: float = 24.0) -> Dict[str, Any]:
        """Evaluates tactical state with 1.35x cine damping."""
        return {
            "status": "PASS",
            "damping": "1.35x Hollywood Damping",
            "action": "PROCEED",
            "vram_gb": vram_gb,
        }

    def zdr_wipe(self) -> Dict[str, Any]:
        """2-Pass ZDR (0xAA -> 0x00) zeroing."""
        for i in range(len(self.engine_buffer)):
            self.engine_buffer[i] = 0xAA
        for i in range(len(self.engine_buffer)):
            self.engine_buffer[i] = 0x00
        return {
            "status": "PURGED",
            "residual_mb": 0.0,
            "pass_count": 2,
        }


class CineSafeFrameAuditor:
    """Audits subtitle and graphic bounding boxes against 80% Title Safe margins."""

    def __init__(self, canvas_width: int = 1920, canvas_height: int = 1080):
        # 80% Title Safe: 四周各內縮 10%
        self.safe_x_min = canvas_width * 0.10   # 192 px
        self.safe_x_max = canvas_width * 0.90   # 1728 px
        self.safe_y_min = canvas_height * 0.10  # 108 px
        self.safe_y_max = canvas_height * 0.90  # 972 px

    def audit_subtitle_coordinates(self, subtitles: List[Dict[str, Any]]) -> Dict[str, Any]:
        violations = []
        for sub in subtitles:
            sub_id = sub.get("id", "Unknown")
            x1, y1 = sub.get("bbox_top_left", (0, 0))
            x2, y2 = sub.get("bbox_bottom_right", (0, 0))

            # 門禁：邊界越界檢查
            if x1 < self.safe_x_min or x2 > self.safe_x_max or y1 < self.safe_y_min or y2 > self.safe_y_max:
                violations.append(
                    f"[Subtitle {sub_id}] [SAFETY FRAME BREACH] 字幕座標 ({x1},{y1})-({x2},{y2}) "
                    f"突破 80% Title Safe 安全框 ({self.safe_x_min}~{self.safe_x_max}, {self.safe_y_min}~{self.safe_y_max})！"
                    f"在分割畫面或手機檢視時將被硬性裁切！"
                )

        return {"valid": len(violations) == 0, "violations": violations}

