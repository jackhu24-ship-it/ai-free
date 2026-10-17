# -*- coding: utf-8 -*-
"""
PHANToM GRID :: good_harvest_director.py
好采鳥智能導演核心 (Good-Harvest Supreme Director)
- 三幕式情緒解析與張力曲線解構
- 6DOF 樣條曲線平滑與 G-Force 限制 (<= 0.2g)
- 嚴格 180° 越軸防護哨兵
"""

import math
from typing import List, Tuple
from .supreme_cinema_spec import CameraKeyframe, CinemaShotIngress


class GoodHarvestDirector:
    def __init__(self, max_g_force: float = 0.2):
        self.max_g_force = max_g_force

    def analyze_emotional_tension(self, script_text: str, declared_tension: float) -> float:
        """依據劇本關鍵字與張力指標融合計算鏡頭能量權重"""
        high_tension_keywords = ["爆炸", "崩潰", "背叛", "開火", "逃亡", "SHOCK", "BETRAYAL", "FIRE"]
        hit_count = sum(1 for kw in high_tension_keywords if kw in script_text.upper())
        boost = min(hit_count * 0.15, 0.4)
        calculated_tension = min(1.0, declared_tension + boost)
        return calculated_tension

    def evaluate_180_degree_rule(self, keyframes: List[CameraKeyframe]) -> bool:
        """
        180 度軸線防護檢查
        檢查相機在 XZ 平面上相對於主體原點 (0, 0, 0) 是否越過對話/視線向量。
        """
        if len(keyframes) < 2:
            return True
        
        initial_sign = 1 if keyframes[0].position[0] >= 0 else -1
        for kf in keyframes[1:]:
            current_sign = 1 if kf.position[0] >= 0 else -1
            if current_sign != initial_sign:
                return False
        return True

    def calculate_spline_jerk_and_smooth(
        self, keyframes: List[CameraKeyframe], fps: float
    ) -> Tuple[List[CameraKeyframe], float, bool]:
        """
        計算 6DOF 樣條加速度 (G-Force)，若超過 0.2g 則注入柔和平滑濾波。
        """
        dt = 1.0 / fps
        max_accel = 0.0
        smoothed_keyframes = [keyframes[0]]

        for i in range(1, len(keyframes) - 1):
            p_prev = keyframes[i - 1].position
            p_curr = keyframes[i].position
            p_next = keyframes[i + 1].position

            # 加速度 a = (p_next - 2*p_curr + p_prev) / (dt^2)
            accel_vec = [
                (p_next[d] - 2 * p_curr[d] + p_prev[d]) / (dt * dt)
                for d in range(3)
            ]
            accel_magnitude = math.sqrt(sum(a * a for a in accel_vec))
            g_force = accel_magnitude / 9.80665

            if g_force > max_accel:
                max_accel = g_force

            if g_force > self.max_g_force:
                # 注入阻尼平滑，調整 p_curr 為前後點中值
                damped_pos = [
                    0.25 * p_prev[d] + 0.5 * p_curr[d] + 0.25 * p_next[d]
                    for d in range(3)
                ]
                new_kf = CameraKeyframe(
                    frame_index=keyframes[i].frame_index,
                    position=damped_pos,
                    rotation_quaternion=keyframes[i].rotation_quaternion,
                    focal_length_mm=keyframes[i].focal_length_mm,
                    aperture_fstop=keyframes[i].aperture_fstop
                )
                smoothed_keyframes.append(new_kf)
            else:
                smoothed_keyframes.append(keyframes[i])

        smoothed_keyframes.append(keyframes[-1])
        intervention = (max_accel > self.max_g_force)
        return smoothed_keyframes, max_accel, intervention

    def process_shot(self, ingress: CinemaShotIngress) -> Tuple[List[CameraKeyframe], float, bool]:
        """好采鳥分鏡主流程"""
        axis_safe = self.evaluate_180_degree_rule(ingress.keyframes)
        if not axis_safe:
            ingress.keyframes = self._enforce_axis_protection(ingress.keyframes)

        smoothed_kfs, max_g, damped = self.calculate_spline_jerk_and_smooth(
            ingress.keyframes, ingress.target_fps
        )
        return smoothed_kfs, max_g, damped

    def _enforce_axis_protection(self, keyframes: List[CameraKeyframe]) -> List[CameraKeyframe]:
        """剛性鏡像收斂越軸軌跡"""
        target_sign = 1 if keyframes[0].position[0] >= 0 else -1
        corrected = []
        for kf in keyframes:
            pos = list(kf.position)
            if (pos[0] >= 0 and target_sign < 0) or (pos[0] < 0 and target_sign > 0):
                pos[0] = target_sign * abs(pos[0]) * 0.1  # 壓回安全軸線側
            corrected.append(
                CameraKeyframe(
                    frame_index=kf.frame_index,
                    position=pos,
                    rotation_quaternion=kf.rotation_quaternion,
                    focal_length_mm=kf.focal_length_mm,
                    aperture_fstop=kf.aperture_fstop
                )
            )
        return corrected
