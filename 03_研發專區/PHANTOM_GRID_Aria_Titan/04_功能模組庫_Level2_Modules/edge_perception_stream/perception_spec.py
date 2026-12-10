# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Level 2 軌道 B: 感知協定抽象規格與資料契約 (perception_spec.py)
模組代號: PG-MOD-06-PERCEPTION-SPEC
依據 SPEC_06 表一臨界邊界矩陣定義常數與資料結構
"""
from dataclasses import dataclass, field
from typing import Dict, Any, Optional, Tuple, List

# 臨界邊界常數定義 (Threshold Constants)
MAX_PAYLOAD_BYTES: int = 64 * 1024       # 單幀負載 <= 64 KB (硬阻斷拋出例外)
NOMINAL_CAPTURE_LATENCY_MS: float = 0.20  # 標稱感測幀擷取延遲 <= 0.20 ms
MAX_CAPTURE_LATENCY_MS: float = 0.50      # 臨界擷取延遲門檻 > 0.50 ms (丟棄殘幀)
NOMINAL_CLOCK_SKEW_MS: float = 0.50       # 標稱 PTP 時鐘偏差 <= 0.50 ms
MAX_CLOCK_SKEW_MS: float = 2.00           # 臨界時鐘偏差門檻 > 2.00 ms (標記不可信)
VRAM_WARN_GIB: float = 45.0              # 顯存軟告警門檻
MAX_VRAM_GIB: float = 50.0               # 顯存看門狗硬熔斷天花板
NOMINAL_DRIFT_THRESHOLD: float = 0.08     # 對極幾何標稱殘差線 e <= 0.08
CRITICAL_DRIFT_THRESHOLD: float = 0.15    # 對極幾何嚴重發散線 e > 0.15
RIGID_DAMPING_FACTOR: float = 1.35        # 剛性阻尼衰減係數 (0.08 < e <= 0.15)
MAX_CONSECUTIVE_BREACHES: int = 3         # 連續嚴重發散幀數閾值 (觸發 ANCHOR_FREEZE 抱閘)

@dataclass
class PerceptionFrame:
    frame_id: int
    timestamp_ms: float
    capture_latency_ms: float
    raw_payload_bytes: int
    epipolar_drift_e: float
    quaternion: Tuple[float, float, float, float] = (0.0, 0.0, 0.0, 1.0)
    point_cloud_pts: int = 2048
    reference_ptp_ms: float = 0.0

@dataclass
class PerceptionOutput:
    frame_id: int
    status: str            # "PASS", "DAMPED_WARNING", "ANCHOR_FREEZE", "DROPPED", "TRIP_BRAKE"
    action: str            # "NOMINAL_DISPATCH", "DAMPED_WARNING", "ANCHOR_FREEZE", "DROP_RESIDUAL", "VRAM_MELTDOWN"
    damping: float         # 1.0, 1.35, or frozen
    drift_e: float
    clock_trusted: bool
    downsampled: bool
    zdr_verified: bool
    sha256_seal: str
    error_message: Optional[str] = None
