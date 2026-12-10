# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Dynamic Physics Critic Engine (critic_engine.py)
模組代號：PG-MOD-04-CRITIC (軌道 B：核心評價算子)
"""

import math
from typing import List, Tuple, Dict, Any


class DynamicCriticEngine:
    """動態物理批判評估引擎 (SRAM 片上擬合演算法)"""

    def __init__(self, quat_tolerance: float = 1e-4, nominal_drift_limit: float = 0.08):
        self.quat_tolerance = quat_tolerance
        self.nominal_drift_limit = nominal_drift_limit

    def verify_quaternion(self, q: List[float]) -> Tuple[bool, float]:
        """檢驗四元數單位範數 ||q|| = 1.0"""
        if len(q) != 4:
            return False, 0.0
        norm = math.sqrt(sum(x * x for x in q))
        is_valid = abs(norm - 1.0) <= self.quat_tolerance
        return is_valid, norm

    def normalize_quaternion(self, q: List[float]) -> List[float]:
        """幾何正則化回退"""
        norm = math.sqrt(sum(x * x for x in q))
        if norm < 1e-6:
            return [0.0, 0.0, 0.0, 1.0]
        return [x / norm for x in q]

    def compute_photometric_drift(self, curr_feat: List[float], prev_feat: List[float]) -> float:
        r"""跨視角光度殘差度量: e = (1 / N) * \sum |f_curr - f_prev|"""
        if len(curr_feat) != len(prev_feat) or len(curr_feat) == 0:
            return 1.0
        diff_sum = sum(abs(c - p) for c, p in zip(curr_feat, prev_feat))
        return diff_sum / len(curr_feat)

    def evaluate_frame_stability(
        self,
        pose_quat: List[float],
        curr_feat: List[float],
        prev_feat: List[float]
    ) -> Dict[str, Any]:
        """端到端綜合穩定度評估"""
        is_quat_valid, q_norm = self.verify_quaternion(pose_quat)
        drift_e = self.compute_photometric_drift(curr_feat, prev_feat)

        has_nan_inf = any(math.isnan(x) or math.isinf(x) for x in curr_feat) or \
                      any(math.isnan(x) or math.isinf(x) for x in pose_quat)

        return {
            "drift_e": round(drift_e, 4),
            "quat_norm": round(q_norm, 5),
            "is_quat_valid": is_quat_valid,
            "has_nan_inf": has_nan_inf,
        }
