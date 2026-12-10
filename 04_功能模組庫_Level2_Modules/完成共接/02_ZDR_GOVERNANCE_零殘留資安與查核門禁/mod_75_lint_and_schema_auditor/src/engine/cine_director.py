"""
PHANToM Grid - MOD_75: CineSafeFrameAuditor
檢核影片字幕與標籤座標是否落在 80% Title Safe 安全框內。
"""
from typing import Dict, Any, List

class CineSafeFrameAuditor:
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
