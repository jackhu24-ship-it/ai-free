# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Level 1 原子小配件
模組代號: PG-MOD-11-KALMAN-FILTER
功能: 卡爾曼濾波晶振溫飄動態補償器 (ClockDriftKalmanFilter)
特點:
  1. 一維自適應卡爾曼濾波器，濾除網路排隊抖動
  2. 晶振頻率溫飄補償 (Clock Drift & Jitter Mitigation)
  3. 剛性阻尼 1.35x 頻率衰減平滑拉回
"""
import math
from typing import Tuple

class ClockDriftKalmanFilter:
    def __init__(self, process_noise_q: float = 1e-4, measurement_noise_r: float = 1e-2):
        self.q = process_noise_q
        self.r = measurement_noise_r
        self.state_x: float = 0.0  # 估計時鐘偏差 (ms)
        self.covariance_p: float = 1.0
        self.damping_scalar: float = 1.0

    def update(self, measured_skew_ms: float, apply_damping: bool = False, damping_factor: float = 1.35) -> Tuple[float, float]:
        # 1. 預測步 (Prediction Step)
        p_pred = self.covariance_p + self.q
        
        # 2. 更新步 (Update Step)
        k_gain = p_pred / (p_pred + self.r)
        self.state_x = self.state_x + k_gain * (measured_skew_ms - self.state_x)
        self.covariance_p = (1.0 - k_gain) * p_pred

        # 3. 剛性頻率阻尼平滑
        if apply_damping:
            self.damping_scalar = damping_factor
            self.state_x = self.state_x / damping_factor
        else:
            self.damping_scalar = 1.0

        return round(self.state_x, 6), round(k_gain, 6)

    def reset(self):
        self.state_x = 0.0
        self.covariance_p = 1.0
        self.damping_scalar = 1.0
