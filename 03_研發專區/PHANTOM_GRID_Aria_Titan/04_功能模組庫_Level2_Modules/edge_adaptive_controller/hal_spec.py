# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Level 2 軌道 B: 邊緣自適應控制器協定規格 (hal_spec.py)
模組代號: PG-MOD-12-HAL-SPEC
依據 SPEC_12 四圖一表技術白皮書定義臨界常數與資料契約
"""
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

# 臨界邊界常數定義 (Threshold Constants)
MAX_COMMAND_LATENCY_MS: float = 1.00        # 指令傳輸延遲硬上限 <= 1.00 ms (超標丟幀外推)
NOMINAL_COMMAND_LATENCY_MS: float = 0.20    # 標稱指令延遲 <= 0.20 ms
MAX_VRAM_GIB: float = 50.0                  # 全域顯存硬紅線 (> 50.0 GiB 立即熔斷)
VRAM_WARN_GIB: float = 45.0                 # 顯存軟預警水位 (啟動記憶體非同步回收)
NOMINAL_SIGMA_THRESHOLD: float = 10.0       # 雅可比條件數標稱平滑門檻 sigma <= 10.0 (1.0x 跟隨)
CRITICAL_SIGMA_THRESHOLD: float = 25.0      # 奇異值突波臨界門檻 10.0 < sigma <= 25.0 (1.35x 剛性阻尼)
RIGID_DAMPING_FACTOR: float = 1.35          # 1.35x 剛性運動衰減阻尼係數
MAX_TORQUE_NM: float = 85.0                 # 最大關節額定扭矩 <= 85.0 Nm
MAX_PAYLOAD_BYTES: int = 64 * 1024          # 控制幀負載上限 <= 64 KB
MAX_CONSECUTIVE_BREACHES: int = 3           # 連續奇異超標次數閾值 (觸發 HAL_LOCKDOWN 抱閘)

class NumericalSingularityError(Exception):
    """浮點數運算異常 (含 NaN / Inf 數值發散)"""
    pass

class HalCommandTimeoutError(Exception):
    """控制指令傳輸逾時異常 (> 1.00 ms)"""
    pass

class HalVRAMMeltdownException(Exception):
    """控制器顯存水位超標熔斷異常 (> 50.0 GiB)"""
    pass

class HalLockdownException(Exception):
    """連續 3 幀奇異值超標觸發 HAL_LOCKDOWN 抱閘急停異常"""
    pass

@dataclass
class HalControlFrame:
    """運動規劃控制指令幀資料契約"""
    frame_id: int
    timestamp_ms: float
    target_torques: List[float] = field(default_factory=lambda: [10.0] * 6)
    singular_values: List[float] = field(default_factory=lambda: [5.0, 4.0, 3.0, 2.0, 1.0, 0.8])
    latency_ms: float = 0.15
    payload_bytes: int = 512

@dataclass
class HalControlOutput:
    """執行機構底盤控制輸出契約"""
    frame_id: int
    status: str                             # "NOMINAL_DRIVE", "DAMPED_DRIVE", "HAL_LOCKDOWN", "COMMAND_DROPPED", "MELTDOWN"
    action: str                             # "NOMINAL_DISPATCH", "RIGID_DAMPING", "ESTOP_BRAKE", "FORWARD_EXTRAPOLATION", "CIRCUIT_TRIP"
    output_torques: List[float]
    condition_sigma: float
    damping_scalar: float                   # 1.0, 1.35
    e_stop_active: bool
    zdr_verified: bool
    worm_receipt_id: str
    sha256_seal: str
    error_message: Optional[str] = None
