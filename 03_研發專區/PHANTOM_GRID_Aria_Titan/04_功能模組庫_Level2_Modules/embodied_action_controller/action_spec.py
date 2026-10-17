# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Embodied Action Controller (PG-MOD-11-ACT)
Step 2 [軌道 B]: 具身動作控制器規格契約、常數與狀態機定義
"""
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from enum import Enum

# ==============================================================================
# 1. 物理邊界與硬性安全常數 (Security Invariants)
# ==============================================================================
MAX_PAYLOAD_BYTES: int = 64 * 1024          # 64 KB 動作幀負載上限
MAX_VRAM_GIB: float = 50.0                  # 50.0 GiB 顯存熔斷警戒線
NOMINAL_LATENCY_BUDGET_MS: float = 2.0      # 微秒級動作循環延遲上限 (< 2.0ms)
NOMINAL_SIGMA_THRESHOLD: float = 10.0       # 雅可比條件數標稱門檻 (sigma <= 10.0)
CRITICAL_SIGMA_THRESHOLD: float = 25.0      # 奇異值突波臨界門檻 (sigma > 25.0 觸發 ESTOP)
RIGID_DAMPING_FACTOR: float = 1.35          # 1.35x 剛性運動衰減阻尼
MAX_JOINT_TORQUE_NM: float = 85.0           # 85.0 Nm 額定關節扭矩邊界
MAX_JERK_LIMIT: float = 15.0                # 15.0 rad/s^3 加加速度防衝擊上限
FTTI_ESTOP_TIMEOUT_MS: float = 50.0         # 50ms ASIL-D 故障容忍時間間隔 (FTTI)

class ActionState(Enum):
    STANDBY = "STANDBY"
    INGRESS = "INGRESS"
    STAGING = "STAGING"
    COMPUTING = "COMPUTING"
    GOVERNANCE = "GOVERNANCE"
    DISPATCHED = "DISPATCHED"
    EMERGENCY_TRIP = "EMERGENCY_TRIP"

@dataclass
class ActionControlFrame:
    """具身動作指令輸入幀資料契約"""
    frame_id: int
    joint_positions: List[float] = field(default_factory=lambda: [0.0] * 6)
    target_torques: List[float] = field(default_factory=lambda: [10.0] * 6)
    gripper_effort: float = 0.5
    jacobian_condition: float = 5.0
    kinematic_jerk: float = 2.0
    payload_bytes: int = 1024
    vram_usage_gb: float = 30.0

@dataclass
class ActionControlOutput:
    """具身執行機構控制輸出契約"""
    frame_id: int
    status: str                             # "PASS", "DAMPED_WARNING", "ESTOP_LOCKDOWN", "TRIP_BRAKE"
    action: str                             # "NOMINAL_DRIVE", "RIGID_DAMPED_DRIVE", "EMERGENCY_LOCKDOWN"
    output_torques: List[float]
    damping: float                          # 1.0, 1.35, 2.5
    condition_sigma: float
    e_stop_active: bool
    zdr_verified: bool
    sha256_seal: str
    error: Optional[Dict[str, Any]] = None
