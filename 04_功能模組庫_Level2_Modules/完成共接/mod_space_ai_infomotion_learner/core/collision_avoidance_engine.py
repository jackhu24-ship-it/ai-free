"""
PHANToM Grid :: MOD_SPACE_AI_INFOMOTION_LEARNER_V3_SS
core/collision_avoidance_engine.py
AABB 2D 幾何碰撞檢測 ✕ 字幕/HUD 熱區動態避讓引擎
"""

from typing import List, Tuple, Dict, Any


class BoundingBox:
    def __init__(self, x: float, y: float, w: float, h: float, label: str = "box"):
        self.x = float(x)
        self.y = float(y)
        self.w = float(w)
        self.h = float(h)
        self.label = label

    @property
    def x_max(self) -> float:
        return self.x + self.w

    @property
    def y_max(self) -> float:
        return self.y + self.h

    def overlaps_with(self, other: "BoundingBox") -> bool:
        """AABB 2D 碰撞重疊檢查"""
        if self.x_max <= other.x or self.x >= other.x_max:
            return False
        if self.y_max <= other.y or self.y >= other.y_max:
            return False
        return True

    def intersection_area(self, other: "BoundingBox") -> float:
        inter_w = max(0.0, min(self.x_max, other.x_max) - max(self.x, other.x))
        inter_h = max(0.0, min(self.y_max, other.y_max) - max(self.y, other.y))
        return inter_w * inter_h


class SubtitleCollisionAvoidanceEngine:
    """字幕與圖表熱區 AABB 動態避讓引擎"""

    def __init__(self, viewport_width: float = 1080.0, viewport_height: float = 1920.0, margin_px: float = 24.0):
        self.viewport_w = viewport_width
        self.viewport_h = viewport_height
        self.margin = margin_px

    def resolve_avoidance(
        self,
        subtitle_box: BoundingBox,
        obstacle_boxes: List[BoundingBox]
    ) -> Dict[str, Any]:
        """計算字幕避讓後的安全錨點與位移量"""
        original_pos = (subtitle_box.x, subtitle_box.y)
        current_box = BoundingBox(subtitle_box.x, subtitle_box.y, subtitle_box.w, subtitle_box.h, subtitle_box.label)
        
        collided = False
        step_down = 10.0
        max_attempts = 100
        attempts = 0

        # 檢查是否與任何障礙熱區碰撞
        while any(current_box.overlaps_with(obs) for obs in obstacle_boxes) and attempts < max_attempts:
            collided = True
            # 平滑沿 Y 軸向下避讓
            current_box.y += step_down
            # 若超出底部視窗邊界，則向上跳越避讓
            if current_box.y_max > (self.viewport_h - self.margin):
                highest_obs = min((obs.y for obs in obstacle_boxes if current_box.overlaps_with(obs)), default=subtitle_box.y)
                current_box.y = max(self.margin, highest_obs - current_box.h - self.margin)
                break
            attempts += 1

        # 最終重疊驗證
        final_overlap_area = sum(current_box.intersection_area(obs) for obs in obstacle_boxes)
        delta_x = current_box.x - original_pos[0]
        delta_y = current_box.y - original_pos[1]

        return {
            "avoidance_triggered": collided,
            "original_coords": original_pos,
            "safe_coords": (current_box.x, current_box.y),
            "delta_vector": (delta_x, delta_y),
            "final_overlap_area": final_overlap_area,
            "is_zero_collision": (final_overlap_area == 0.0),
        }
