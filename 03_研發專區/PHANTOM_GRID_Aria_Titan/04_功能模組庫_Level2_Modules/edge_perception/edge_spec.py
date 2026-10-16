"""
PHANToM Grid // Spec 06: Edge Sensor Feeder Specification Contract
Module: PG-MOD-06-EDGE
Layer: Level 2 - Functional Modules
Compliance: ISO 26262 ASIL-D / PTP IEEE-1588 / 1kHz IMU / 1.35x Damping / ZDR Standard
"""

import enum
from typing import Dict, List, Optional, Tuple, Any

class EdgeStreamStatus(str, enum.Enum):
    STREAM_NOMINAL = "STREAM_NOMINAL"           # 標稱放行 (e <= 0.08, Skew <= 5.0ms, Damping 1.0x)
    DAMPED_WARNING = "DAMPED_WARNING"           # 幾何漂移 (0.08 < e <= 0.15, 1.35x 剛性阻尼)
    ANCHOR_FREEZE = "ANCHOR_FREEZE"             # 嚴重失步 (e > 0.15 或連錯 >= 3, 凍結回滾安全位姿)
    PTP_SYNC_FAULT = "PTP_SYNC_FAULT"           # 時鐘失步 (> 5.0ms 熔斷)
    VRAM_OVERFLOW = "VRAM_OVERFLOW"             # 顯存水位超標 (> 50GB 熔斷)

class SensorFrameContract:
    """邊緣多源感測資料合約 (相機/IMU 融合幀)"""
    def __init__(self, frame_id: str, timestamp_ns: int, ptp_skew_ms: float, 
                 epipolar_drift: float, vram_gb: float, imu_rate_hz: float = 1000.0):
        if ptp_skew_ms > 5.0:
            raise ValueError(f"PTP Skew {ptp_skew_ms}ms exceeds 5.0ms hard ceiling!")
        if vram_gb > 50.0:
            raise ValueError(f"VRAM allocation {vram_gb}GB exceeds 50GB hard ceiling!")

        self.frame_id = frame_id
        self.timestamp_ns = timestamp_ns
        self.ptp_skew_ms = ptp_skew_ms
        self.epipolar_drift = epipolar_drift
        self.vram_gb = vram_gb
        self.imu_rate_hz = imu_rate_hz