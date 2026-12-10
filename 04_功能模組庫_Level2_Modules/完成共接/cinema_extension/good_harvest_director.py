# -*- coding: utf-8 -*-
"""
PHANToM GRID :: 好采鳥智能分鏡外掛模組 (good_harvest_director.py)
"""
from typing import List, Dict, Any, Tuple
from supreme_cinema_spec import HollywoodCinemaSpecs, SplineJerkViolationException, CameraKeyframe, CinemaShotIngress

class GoodHarvestDirector:
    def __init__(self, specs: HollywoodCinemaSpecs):
        self.specs = specs

    def parse_script_beats(self, script_text: str) -> List[Dict[str, Any]]:
        raw_beats = [s.strip() for s in script_text.split(";") if s.strip()]
        shot_list = []
        for idx, beat in enumerate(raw_beats):
            is_close_up = "特寫" in beat or "close" in beat.lower()
            shot_list.append({
                "shot_id": f"SC01_SH{idx + 1:02d}",
                "beat_description": beat,
                "scale": "CU" if is_close_up else "WS",
                "lens_mm": 50.0 if is_close_up else 35.0,
                "duration_frames": 72
            })
        return shot_list

    def solve_camera_spline(self, waypoints: List[List[float]], jerk_sim_g: float) -> Tuple[List[float], float]:
        if jerk_sim_g > self.specs.MAX_SPLINE_JERK_G:
            raise SplineJerkViolationException(f"Spline Jerk {jerk_sim_g}g > {self.specs.MAX_SPLINE_JERK_G}g")
        return [w * (1.0 / (1.0 + jerk_sim_g)) for w in waypoints[0]], jerk_sim_g