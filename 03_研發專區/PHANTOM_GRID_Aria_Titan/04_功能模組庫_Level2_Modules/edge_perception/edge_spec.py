# -*- coding: utf-8 -*-
from dataclasses import dataclass
from typing import Dict, Any, List, Optional

MAX_CAPTURE_LATENCY_MS = 0.50   # 擷取延遲硬門禁 (0.5ms)
MAX_PTP_SKEW_MS = 2.00          # PTP 時鐘偏差門禁 (2.0ms)
MAX_VRAM_GIB = 50.0             # 顯存看門狗硬牆 (50.0 GiB)
NOMINAL_DRIFT_THRESHOLD = 0.08  # 幾何漂移警戒線
RIGID_DAMPING_FACTOR = 1.35     # 剛性阻尼自適應係數
RING_BUFFER_CAPACITY = 1024     # 環形緩衝池容量

@dataclass
class EdgeSensorFrame:
    frame_id: int
    timestamp_ptp: float
    capture_latency_ms: float
    point_cloud_points: int
    epipolar_drift_e: float
    vram_peak_gb: float

@dataclass
class EdgeDispatchResult:
    status: str
    action: str
    damping: float
    frame_id: int
    zdr_purged: bool
    error_message: Optional[str] = None