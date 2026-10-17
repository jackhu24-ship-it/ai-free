"""
PHANToM Grid // Spec 08: Critic Audit Agent Specification Contract
Module: PG-MOD-08-CRITIC
Layer: Level 2 - Functional Modules
Compliance: ISO 26262 ASIL-D Zero-Split-Brain / ZDR Standard
"""

import enum
import math
from typing import Dict, List, Optional, Tuple, Any


class CriticDecision(str, enum.Enum):
    """自省審計裁決枚舉"""
    PASS_NOMINAL = "PASS_NOMINAL"           # 正常放行 (Step Factor 1.0x)
    DAMPED_WARNING = "DAMPED_WARNING"       # 輕度漂移 (注入 1.35x 剛性阻尼)
    CIRCUIT_BREAKER = "CIRCUIT_BREAKER"     # 重度發散/連錯 (Anchor Freeze 抱閘回滾)
    VRAM_OVERFLOW = "VRAM_OVERFLOW"         # 顯存破線 (>50GB 硬熔斷)


class FSMState(str, enum.Enum):
    """四階段生命週期狀態機"""
    STATE_STANDBY = "STATE_STANDBY"
    STATE_INGRESS_EVAL = "STATE_INGRESS_EVAL"
    STATE_STAGING_POOL = "STATE_STAGING_POOL"
    STATE_SCORING_COMPUTE = "STATE_SCORING_COMPUTE"
    STATE_DAMPING_ENGAGED = "STATE_DAMPING_ENGAGED"
    STATE_CIRCUIT_TRIPPED = "STATE_CIRCUIT_TRIPPED"
    STATE_ZDR_PURGE = "STATE_ZDR_PURGE"


class CriticFrameContract:
    """去噪特徵評審合約"""

    def __init__(
        self,
        frame_id: str,
        step_id: int,
        quaternion: Tuple[float, float, float, float],
        epipolar_drift: float,
        vram_allocated_gb: float,
        feature_norm: float
    ):
        if vram_allocated_gb > 50.0:
            raise ValueError(f"VRAM allocation {vram_allocated_gb}GB exceeds 50GB hard ceiling!")

        self.frame_id = frame_id
        self.step_id = step_id
        self.quaternion = quaternion
        self.epipolar_drift = epipolar_drift
        self.vram_allocated_gb = vram_allocated_gb
        self.feature_norm = feature_norm

    def check_quaternion_orthogonality(self) -> bool:
        """檢驗四元數單位範數 ||q|| = 1.0 ± 1e-3"""
        q0, q1, q2, q3 = self.quaternion
        norm = math.sqrt(q0 * q0 + q1 * q1 + q2 * q2 + q3 * q3)
        return abs(norm - 1.0) <= 1e-3