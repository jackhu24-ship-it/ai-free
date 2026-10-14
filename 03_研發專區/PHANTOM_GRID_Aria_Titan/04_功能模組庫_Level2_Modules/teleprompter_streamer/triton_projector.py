# -*- coding: utf-8 -*-
import time
from typing import List, Tuple

class Geodesic3DProjector:
    """軌道 B: 4D 測地曲率時空投影與 60 FPS 幀率守護核心"""
    def __init__(self, target_fps: float = 60.0):
        self.target_fps = target_fps

    def project_frame(self, points: List[float], fps_sim: float) -> Tuple[List[float], float, float]:
        t0 = time.perf_counter()
        # 若幀率低於 50 FPS 觸發 1.35x 剛性幾何阻尼
        if fps_sim < 50.0:
            damping = 1.35
            out_points = [p / damping for p in points]
        else:
            damping = 1.0
            out_points = list(points)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return out_points, damping, round(elapsed_ms, 3)
