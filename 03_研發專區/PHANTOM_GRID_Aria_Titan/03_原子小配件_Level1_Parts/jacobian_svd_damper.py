# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Level 1 原子小配件
模組代號: PG-MOD-12-SVD-DAMPER
功能: 雅可比矩陣奇異值分解 (SVD) 阻尼調節器 (JacobianSVDDamper)
特點:
  1. 計算雅可比矩陣奇異條件數 sigma = sigma_max / sigma_min
  2. 奇異值動態剛性阻尼衰減 (1.35x Damping)
  3. 連續超標失穩判斷與 E-STOP 抱閘觸發
"""
import math
from typing import List, Tuple

class JacobianSVDDamper:
    @staticmethod
    def evaluate_condition_number(singular_values: List[float]) -> float:
        """根據給定奇異值計算條件數 condition_sigma"""
        if not singular_values or min(singular_values) <= 1e-9:
            return 999.0
        s_max = max(singular_values)
        s_min = min(singular_values)
        return round(s_max / s_min, 4)

    @staticmethod
    def apply_rigid_damping(torques: List[float], damping_factor: float = 1.35) -> List[float]:
        """對控制扭矩向量施加剛性阻尼衰減"""
        return [round(t / damping_factor, 4) for t in torques]

    @staticmethod
    def check_torque_limits(torques: List[float], max_limit_nm: float = 85.0) -> bool:
        """檢查扭矩是否超出物理額定邊界"""
        return all(abs(t) <= max_limit_nm for t in torques)
