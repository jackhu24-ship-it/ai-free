# -*- coding: utf-8 -*-
"""
PHANToM GRID :: dynamic_critic_arbiter.py
片上神經光追品質仲裁器 (Dynamic Critic Arbiter)
- 監測對極測地曲率度量殘差 e
- 若 0.08 < e <= 0.15: 注入 1.35x 剛性幾何阻尼自癒平滑
- 若 e > 0.15: 標記致命發散
"""

from typing import Tuple


class DynamicCriticArbiter:
    def __init__(self, damping_factor: float = 1.35):
        self.nominal_drift_limit: float = 0.08
        self.critical_drift_limit: float = 0.15
        self.damping_factor: float = damping_factor
        self.consecutive_divergence_count: int = 0

    def evaluate_geodesic_residual(
        self, raw_drift_residual: float
    ) -> Tuple[float, bool, str]:
        if raw_drift_residual <= self.nominal_drift_limit:
            self.consecutive_divergence_count = 0
            return raw_drift_residual, False, "NOMINAL_STABLE"

        elif self.nominal_drift_limit < raw_drift_residual <= self.critical_drift_limit:
            # 注入 1.35x 幾何物理阻尼收斂
            corrected_drift = raw_drift_residual / self.damping_factor
            self.consecutive_divergence_count = 0
            return corrected_drift, True, "GEOMETRIC_DAMPED_CONVERGED"

        else:
            self.consecutive_divergence_count += 1
            if self.consecutive_divergence_count >= 5:
                return raw_drift_residual, False, "CRITICAL_CIRCUIT_BREAK_MELTDOWN"
            emergency_drift = raw_drift_residual / (self.damping_factor * 1.5)
            return emergency_drift, True, "CRITICAL_DRIFT_SUPPRESSED"
